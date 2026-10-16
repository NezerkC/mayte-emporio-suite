# Especificación de App Móvil: Auditoría de Boletas en Puerta y Recepción por Embalaje

> **Objetivo:** Proveer una única Progressive Web App (PWA) móvil adaptativa con dos pantallas operativas ultra rápidas: **Modo Puerta (Revisión de Boletas)** y **Modo Andén (Calculadora de Recepción)**.

---

## 1. Modo Puerta: Verificador Visual de Boletas (Anti-Merma y Anti-Carrusel)

### El Problema Operativo en Tienda
Revisar una boleta térmica llena de texto pequeño contra bolsas negras o cajas cerradas en la puerta de Alameda 2432 genera tres fallas:
1. **Lentitud:** Se arma una segunda fila para poder salir del local.
2. **Error visual:** El guardia lee un código o descripción abreviada y no distingue si el cliente lleva el modelo correcto o una caja de mayor valor.
3. **Robo por "Carrusel de Boleta":** Un comprador sale con una boleta válida, se la pasa a un cómplice afuera y este vuelve a salir con la misma boleta y otra tanda de mercadería idéntica.

### Flujo Técnico de la Solución
En lugar de depender únicamente de OCR sobre papel arrugado, la solución combina dos vías:
- **Vía A (Ticket con QR de Pre-venta / Caja):** Cada boleta o vale de caja imprime un código QR único firmado (`receipt_id`). El guardia apunta con la cámara del teléfono y en menos de 200 ms ve las **fotografías grandes de los productos** y la cantidad exacta de bultos o unidades.
- **Vía B (Lectura asistida de boleta SII / OCR rápido):** Si la boleta proviene de una terminal externa cerrada, la cámara lee el timbre electrónico PDF417 o el número de folio mediante la API nativa `BarcodeDetector` del navegador móvil.

```mermaid
sequenceDiagram
    participant Cliente as Cliente en Puerta
    participant Guardia as App Móvil Guardia
    participant API as Backend / Base de Datos

    Cliente->>Guardia: Entrega boleta física en la salida
    Guardia->>API: Escanea código QR / Folio de boleta
    alt Boleta ya fue utilizada para salir antes
        API-->>Guardia: ALERTA ROJA: Boleta ya validada hace X min (Intento de Carrusel)
    else Boleta válida y pendiente de salida
        API-->>Guardia: Muestra FOTOS GRANDES + Cantidades exactas (Bultos/Unidades)
        Guardia->>Guardia: Verifica visualmente las bolsas en 3 segundos
        Guardia->>API: Presiona botón gigante [ MARCAR SALIDA OK ]
        API-->>Guardia: Boleta quemada (Estado: CHECKED_OUT)
    end
```

### Tabla de Control de Salida de Boletas (SQL)

```sql
CREATE TABLE sales_receipts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    folio_number VARCHAR(50) NOT NULL UNIQUE,
    warehouse_id UUID NOT NULL REFERENCES warehouses(id),
    total_amount INTEGER NOT NULL,
    checkout_status VARCHAR(30) NOT NULL DEFAULT 'PENDING_EXIT', -- 'PENDING_EXIT', 'CLEARED_AT_DOOR', 'FLAGGED'
    issued_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    cleared_at TIMESTAMPTZ,
    cleared_by_guard VARCHAR(100)
);

CREATE TABLE sales_receipt_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    receipt_id UUID NOT NULL REFERENCES sales_receipts(id) ON DELETE CASCADE,
    product_id UUID NOT NULL REFERENCES products(id),
    packaging_unit_id UUID NOT NULL REFERENCES packaging_units(id),
    quantity INTEGER NOT NULL CHECK (quantity > 0)
);
```

---

## 2. Modo Andén: Calculadora Adaptativa de Recepción por Embalaje

### Flujo de Ingesta Directa desde el Teléfono
Con un ritmo de **20 contenedores al mes**, los bultos a veces cambian su factor de empaque según el proveedor chino (un lote viene de 120 unidades por caja máster y el siguiente viene de 144). La pantalla móvil del bodeguero permite ajustar el factor en vivo y calcula el total antes de impactar la base de datos:

```
+---------------------------------------------------+
|  MODO BODEGA: DESCARGA DE CAMIÓN     [OFFLINE 🟢] |
+---------------------------------------------------+
|  PRODUCTO: Termo Acero 1L (SKU: TER-009)          |
|  [ Foto de Referencia de la Caja Máster ]         |
+---------------------------------------------------+
|  CONFIGURACIÓN DEL EMBALAJE RECIBIDO:             |
|  1 Bulto (Master Carton) contiene:                |
|  [ - ]   12   [ + ] Cajas Interiores              |
|  Cada Caja Interior contiene:                     |
|  [ - ]    6   [ + ] Unidades                      |
|  >> FACTOR CALCULADO: 72 Unidades por Bulto       |
+---------------------------------------------------+
|  CANTIDAD DE BULTOS BAJADOS DEL CAMIÓN:           |
|                                                   |
|        [ -1 ]      [  25 BULTOS  ]     [ +1 ]     |
|                    [ +5 ]   [ +10 ]               |
|                                                   |
|  TOTAL A INGRESAR A STOCK: 1.800 UNIDADES         |
+---------------------------------------------------+
|      [ ✅ CONFIRMAR E INGRESAR A BODEGA ]         |
+---------------------------------------------------+
```

### Ventajas Técnicas de esta Interfaz
1. **Cero cálculo mental del operario:** El bodeguero solo cuenta cajas grandes (*bultos*) y verifica en la etiqueta externa del cartón cuántas unidades dice traer. La app multiplica y llama a `register_container_intake()`.
2. **Adaptabilidad móvil:** Diseño basado en `CSS Grid` con botones de mínimo `56px × 56px` para poder operarse con una sola mano o con guantes de carga.
