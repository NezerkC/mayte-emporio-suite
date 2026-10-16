# Blueprint de Arquitectura y Estrategia: Mayte Emporio

> **Objetivo:** Transformar la recepción logística y control de existencias de Mayte Emporio mediante un módulo de captura rápida (Vertical Slice), eliminando la planilla de papel sin alterar el ritmo físico de descarga.

---

## 1. Perfil del Prospecto y Diagnóstico Operativo

### Perfil de Carlos Ortega
- **Estilo de gestión:** Pragmático, enfocado en el flujo de caja, la rotación rápida de mercadería y la presencia en el piso de venta/galpón.
- **Relación con la tecnología:** Resistencia natural al software administrativo tradicional. Prioriza herramientas que no requieran manual de uso ni capacitación formal.
- **Volumen estimado:** 50 a 60 contenedores anuales de bazar, menaje y productos virales desde China.

### La Fricción Real (Puntos de Pérdida)
1. **Pérdida por merma no detectada:** La planilla de papel no permite conciliar en tiempo real si faltaron 5 bultos dentro de un camión con 800 bultos mixtos.
2. **Ceguera de stock para preventa:** La mercadería que llega tarda horas o días en registrarse en el sistema contable o de ventas, frenando la rotación inmediata.
3. **Fricción humana:** Operarios apurados descargando bultos pesados con guantes; cualquier sistema que exija tipear texto será abandonado inmediatamente.

---

## 2. Propuesta Comercial (Discurso No Técnico)

> [!IMPORTANT]
> **Regla de oro de la venta:** No se menciona "base de datos", "PostgreSQL", "cloud" ni "sincronización". Se habla en términos de tiempo, control y dinero.

```
"Carlos, sé que mover 60 contenedores al año a mano te expone a que en cada camión se pierdan bultos o se trabe el local. No vengo a traerte un sistema de oficina para que te sientes a tipear. 

Vengo a darte una pantalla para el celular o colector con tres botones gigantes para que el bodeguero toque la pantalla a la velocidad que bajan las cajas del camión. Al cerrar el camión, te dice exactamente qué llegó, qué faltó de China y qué mercadería tenés disponible para despachar en el minuto cero."
```

---

## 3. Arquitectura del Vertical Slice: Inbound / Recepción

Para garantizar que el sistema nunca frene la descarga, la arquitectura física y lógica se fundamenta en **Local-First con conciliación asíncrona**.

```mermaid
flowchart TD
    subgraph Campo ["Operación en Galpón (Edge)"]
        Scanner["Terminal Móvil / Celular"] -->|1. Eventos de Conteo| SQLite["Persistencia Local (SQLite / PouchDB)"]
    end

    subgraph SyncEngine ["Sincronización Asíncrona"]
        SQLite -->|2. Batch Sync en segundo plano| SyncService["Sync Worker / Queue"]
    end

    subgraph Backend ["Servicios Centrales (Monolito Modular)"]
        SyncService -->|3. Ingesta Transaccional| InboundAPI["Inbound Context API"]
        InboundAPI -->|4. Registro Append-Only| DB[(PostgreSQL Master)]
        InboundAPI -->|5. Trigger de Conciliación| Reconciler["Motor de Discrepancias"]
        ManifestData["Packing List de China"] --> Reconciler
        Reconciler -->|6. Generación| Report["Alerta de Merma y Faltantes"]
    end
```

### Principios Arquitectónicos Aplicados
- **Local-First (Offline):** La terminal móvil registra eventos de conteo en su almacenamiento local. Si la estructura metálica del galpón bloquea la señal, la app sigue respondiendo en menos de 50 ms.
- **Append-Only Logging:** Cada acción de escaneo o conteo es un evento inmutable (`IntakeItemRecorded`). No se sobreescribe el stock durante la operación.
- **Cálculo de Jerarquía de Empaque:** Todo producto tiene una unidad base indivisible y factores multiplicadores para bultos (Master Cartons) y displays.

---

## 4. Modelo de Datos Relacional (PostgreSQL DDL)

Este esquema soporta la recepción por bultos y la posterior venta fraccionada sin desfasajes de stock.

```sql
-- 1. Catálogo base y factores de empaque
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    base_unit VARCHAR(20) NOT NULL DEFAULT 'UNIT', -- 'UNIT', 'PIECE'
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE packaging_units (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    unit_name VARCHAR(50) NOT NULL, -- 'MASTER_CARTON', 'DISPLAY_BOX'
    conversion_factor INTEGER NOT NULL CHECK (conversion_factor > 0), -- Ej: 1 Master Carton = 144 unidades
    barcode VARCHAR(100) UNIQUE,
    is_default_intake BOOLEAN NOT NULL DEFAULT FALSE
);

-- 2. Embarque y Manifiesto (lo que viene de China)
CREATE TABLE shipments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    identifier VARCHAR(100) NOT NULL UNIQUE, -- Ej: 'CONT-MSKU-2026-04'
    status VARCHAR(30) NOT NULL DEFAULT 'PLANNED', -- 'PLANNED', 'DISCHARGING', 'COMPLETED'
    expected_arrival DATE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE shipment_manifest_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    shipment_id UUID NOT NULL REFERENCES shipments(id) ON DELETE CASCADE,
    product_id UUID NOT NULL REFERENCES products(id),
    expected_packages INTEGER NOT NULL CHECK (expected_packages >= 0),
    packaging_unit_id UUID NOT NULL REFERENCES packaging_units(id)
);

-- 3. Sesión de Descarga y Registro Físico de Campo
CREATE TABLE reception_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    shipment_id UUID NOT NULL REFERENCES shipments(id),
    operator_name VARCHAR(100) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'OPEN', -- 'OPEN', 'RECONCILED'
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    closed_at TIMESTAMPTZ
);

-- Registro atómico de cada bulto/pallet que baja del camión
CREATE TABLE intake_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES reception_sessions(id) ON DELETE CASCADE,
    product_id UUID NOT NULL REFERENCES products(id),
    packaging_unit_id UUID NOT NULL REFERENCES packaging_units(id),
    packages_counted INTEGER NOT NULL DEFAULT 1 CHECK (packages_counted > 0),
    captured_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Multi-Sucursal (Santiago / Temuco) y Transferencias en Tránsito
CREATE TABLE warehouses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(20) NOT NULL UNIQUE, -- 'STGO-ALAMEDA', 'TEMUCO-CENTRO'
    name VARCHAR(100) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE stock_transfers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    origin_warehouse_id UUID NOT NULL REFERENCES warehouses(id),
    destination_warehouse_id UUID NOT NULL REFERENCES warehouses(id),
    status VARCHAR(30) NOT NULL DEFAULT 'IN_TRANSIT', -- 'IN_TRANSIT', 'RECEIVED', 'DISCREPANCY'
    dispatched_by VARCHAR(100) NOT NULL,
    received_by VARCHAR(100),
    dispatched_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    received_at TIMESTAMPTZ,
    CHECK (origin_warehouse_id <> destination_warehouse_id)
);

-- 5. Conciliación y Stock Real Verificado por Sucursal
CREATE TABLE stock_ledger (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    warehouse_id UUID NOT NULL REFERENCES warehouses(id),
    product_id UUID NOT NULL REFERENCES products(id),
    quantity_base_units INTEGER NOT NULL, -- Siempre en la unidad mínima (+ entrada, - salida)
    movement_type VARCHAR(50) NOT NULL, -- 'INBOUND_RECEPTION', 'TRANSFER_OUT', 'TRANSFER_IN', 'POS_SALE', 'ADJUSTMENT'
    reference_id UUID NOT NULL, -- Apunta a reception_sessions, stock_transfers o sales
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

## 5. Wireframe Conceptual de la Pantalla de Campo (UI)

La pantalla del operario debe minimizar el margen de error y operar a un solo pulgar:

```
+------------------------------------------+
|  CAMIÓN: CONT-MSKU-2026-04   [OFFLINE 🟢] |
+------------------------------------------+
|  BULTOS CONTADOS: 485 / 800              |
|  [████████████░░░░░░░░░░░░░] 60%        |
+------------------------------------------+
|  ÚLTIMO REGISTRADO:                      |
|  >> JUGUETE AUTO POLICIA (SKU: JUG-102)  |
|     1 Master Carton (144 un.)            |
+------------------------------------------+
|                                          |
|        [ 📷 ESCANEAR CÓDIGO BARRAS ]     |
|                                          |
|  O SELECCIÓN RÁPIDA POR BOTÓN:           |
|  +------------------+ +----------------+ |
|  |   JUGUETES +1    | |   MENAJE +1    | |
|  +------------------+ +----------------+ |
|  |   BAZAR +1       | |   FERRETERÍA+1 | |
|  +------------------+ +----------------+ |
|                                          |
+------------------------------------------+
|  [ CERRAR SESIÓN DE CAMIÓN Y CONCILIAR ] |
+------------------------------------------+
```

---

## 6. Hoja de Ruta de Implementación Pragmática

```mermaid
flowchart LR
    Fase1["Fase 1: Inbound (Descarga)
    - PWA Móvil Offline
    - Conciliación de bultos
    - Cero mermas"] --> Fase2["Fase 2: Pasilleros (POS)
    - Cobro por celular en pasillo
    - Reducción de filas
    - Ticket digital"]
    Fase2 --> Fase3["Fase 3: B2B Mayorista
    - Catálogo online de bultos
    - Despacho a regiones"]
```

1. **Semana 1:** Mockup interactivo en móvil de la pantalla de descarga y prueba de velocidad de carga con un lote de 20 bultos ficticios.
2. **Semana 2:** Backend en PostgreSQL + endpoints de ingesta con sincronización local.
3. **Semana 3:** Validación en terreno al pie de un camión real comparando el resultado del sistema contra la planilla de papel.
