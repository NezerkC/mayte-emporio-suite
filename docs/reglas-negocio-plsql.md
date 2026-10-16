# Reglas de Negocio en PL/pgSQL: Rotación Viral y Conversión de Embalajes

> **Propósito Arquitectónico:** Delegar al motor PostgreSQL los cálculos matemáticos intensivos (conversión atómica de bultos a unidades y cálculo de velocidad de rotación de stock), manteniendo las notificaciones externas (WhatsApp/UI) desacopladas en la capa de aplicación.

---

## 1. Conversión Automática de Embalaje en Recepción de Camiones

Cuando el operario registra en su teléfono que bajaron `N` bultos (*Master Cartons*) de un camión, esta función en PL/pgSQL calcula automáticamente las unidades base indivisibles e impacta el libro mayor de stock (`stock_ledger`) en una sola transacción ACID.

```sql
CREATE OR REPLACE FUNCTION register_container_intake(
    p_session_id UUID,
    p_warehouse_id UUID,
    p_product_id UUID,
    p_packaging_unit_id UUID,
    p_packages_counted INTEGER
) RETURNS INTEGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_conversion_factor INTEGER;
    v_total_base_units INTEGER;
BEGIN
    -- 1. Obtener el factor de conversión del embalaje (ej. 1 Bulto = 144 unidades)
    SELECT conversion_factor INTO v_conversion_factor
    FROM packaging_units
    WHERE id = p_packaging_unit_id AND product_id = p_product_id;

    IF v_conversion_factor IS NULL THEN
        RAISE EXCEPTION 'Factor de empaque no encontrado para el producto %', p_product_id;
    END IF;

    -- 2. Calcular el total de unidades base que entran a bodega
    v_total_base_units := p_packages_counted * v_conversion_factor;

    -- 3. Registrar el evento físico de descarga
    INSERT INTO intake_events (
        session_id, product_id, packaging_unit_id, packages_counted
    ) VALUES (
        p_session_id, p_product_id, p_packaging_unit_id, p_packages_counted
    );

    -- 4. Impactar el libro mayor de stock en unidades mínimas
    INSERT INTO stock_ledger (
        warehouse_id, product_id, quantity_base_units, movement_type, reference_id
    ) VALUES (
        p_warehouse_id, p_product_id, v_total_base_units, 'INBOUND_RECEPTION', p_session_id
    );

    RETURN v_total_base_units;
END;
$$;
```

---

## 2. Motor de Detección de "Enfriamiento Viral" (Curva 1.000 → 10 un/día)

Con un flujo de **20 contenedores al mes**, un producto que pierde popularidad en TikTok bloquea espacio físico crítico. Esta vista y función comparan la velocidad de venta de las últimas **24 horas** contra el promedio de los **3 días previos**, calculando cuántos días tardará en vaciarse el stock actual (`days_of_inventory_left`).

```sql
CREATE OR REPLACE VIEW vw_product_viral_velocity AS
WITH stock_summary AS (
    SELECT 
        warehouse_id,
        product_id,
        SUM(quantity_base_units) AS current_stock_units
    FROM stock_ledger
    GROUP BY warehouse_id, product_id
    HAVING SUM(quantity_base_units) > 0
),
sales_velocity AS (
    SELECT 
        warehouse_id,
        product_id,
        -- Unidades vendidas en las últimas 24 horas
        COALESCE(SUM(ABS(quantity_base_units)) FILTER (
            WHERE movement_type = 'POS_SALE' 
              AND created_at >= NOW() - INTERVAL '24 hours'
        ), 0) AS sold_last_24h,
        -- Promedio diario vendido entre hace 4 días y hace 24 horas
        COALESCE(SUM(ABS(quantity_base_units)) FILTER (
            WHERE movement_type = 'POS_SALE' 
              AND created_at >= NOW() - INTERVAL '96 hours'
              AND created_at < NOW() - INTERVAL '24 hours'
        ) / 3.0, 0) AS avg_daily_prev_3d
    FROM stock_ledger
    GROUP BY warehouse_id, product_id
)
SELECT 
    s.warehouse_id,
    p.id AS product_id,
    p.sku,
    p.name AS product_name,
    s.current_stock_units,
    v.sold_last_24h,
    ROUND(v.avg_daily_prev_3d, 1) AS avg_daily_prev_3d,
    -- Porcentaje de caída o subida de velocidad
    CASE 
        WHEN v.avg_daily_prev_3d > 0 THEN 
            ROUND(((v.sold_last_24h - v.avg_daily_prev_3d) / v.avg_daily_prev_3d) * 100, 1)
        ELSE 0 
    END AS velocity_change_pct,
    -- Días estimados para agotar el stock al ritmo actual
    CASE 
        WHEN v.sold_last_24h > 0 THEN ROUND(s.current_stock_units::NUMERIC / v.sold_last_24h, 1)
        ELSE 999 
    END AS days_to_clear_stock
FROM stock_summary s
JOIN products p ON p.id = s.product_id
LEFT JOIN sales_velocity v ON v.warehouse_id = s.warehouse_id AND v.product_id = s.product_id;
```

---

## 3. Regla Automática de Liquidación y Sugerencia de Contenido para el Fundador

Esta función devuelve la lista priorizada de acciones comerciales del día para que un worker automático se la envíe por WhatsApp a Carlos Ortega cada mañana, manteniéndolo enfocado en grabar videos de los productos que necesitan rotación urgente:

```sql
CREATE OR REPLACE FUNCTION get_daily_clearance_actions(p_warehouse_id UUID)
RETURNS TABLE (
    sku VARCHAR,
    product_name VARCHAR,
    current_stock INTEGER,
    alert_level VARCHAR,
    recommended_action TEXT
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT 
        v.sku,
        v.product_name,
        v.current_stock_units::INTEGER,
        CASE 
            WHEN v.velocity_change_pct <= -60 AND v.days_to_clear_stock > 7 THEN 'CRITICO_ENFRIAMIENTO'
            WHEN v.days_to_clear_stock > 14 THEN 'STOCK_ESTANCADO'
            ELSE 'ROTACION_ACTIVA'
        END::VARCHAR AS alert_level,
        CASE 
            WHEN v.velocity_change_pct <= -60 AND v.days_to_clear_stock > 7 THEN 
                'Caída abrupta de ventas (' || v.velocity_change_pct || '%). Grabar TikTok de remate hoy o activar descuento por bulto cerrado.'
            WHEN v.days_to_clear_stock > 14 THEN 
                'Ocupando bodega (' || v.days_to_clear_stock || ' días para agotar). Armar pack mayorista para clientes de regiones.'
            ELSE 
                'Mantener precio normal.'
        END AS recommended_action
    FROM vw_product_viral_velocity v
    WHERE v.warehouse_id = p_warehouse_id
      AND (
          (v.velocity_change_pct <= -50 AND v.days_to_clear_stock > 5)
          OR v.days_to_clear_stock > 14
      )
    ORDER BY v.current_stock_units DESC;
END;
$$;
```
