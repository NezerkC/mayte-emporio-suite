# Plan de Proyecto: Carlitos Emporio — Admin de Inventario, Métricas y Vitrina Fullstack

> **Fecha:** 2026-11-25  
> **Estado:** Propuesta de Planificación (pendiente de aprobación)  
> **Base Visual:** `design/landing/carlitos-emporio.html` (`Nero Portoro & Oro 24K`) + `design/tokens/tokens.css`  
> **Estándares aplicados:** `02-Patrones/Agente Hexagonal.md`, `09-Frameworks/Agente React.md`, `10-Persistencia/Agente PostgreSQL.md`, `hermes-server-ops`

---

## 1. Visión y Alcance Pragmático

### 1.1 Problema a Resolver
La vitrina actual (`design/landing/carlitos-emporio.html`) es estática/solo lectura con 8 SKUs en JSON local (`design/landing/catalog-data.json`) y sin módulo operativo para que Carlos administre inventario, revise métricas de valorización/stock/márgenes o filtre y edite productos por categoría conectado a PostgreSQL.

### 1.2 En Scope (Vertical Slice Fullstack)
1. **Base de Datos PostgreSQL (CT100 `192.168.3.150:5432`):**
   - Extender `sql/schema_and_rules.sql` agregando categorías (`categories`), costos, precios anteriores, reglas mayoristas, banderas de oferta, umbral de bajo stock y `version` para *optimistic locking*.
   - Mantener el libro mayor inmutable `stock_ledger`, sucursales (`STGO-ALAMEDA`, `TEMUCO-CENTRO`) y la vista `vw_product_viral_velocity`.
2. **Backend Modular Hexagonal (`apps/api`):**
   - API REST tipada con validación estricta en fronteras (Zod) y transacciones ACID para alta/edición de SKUs, precios, ofertas y movimientos de stock (`INBOUND_RECEPTION`, `ADJUSTMENT`, `TRANSFER`).
   - Endpoints agregados para KPIs y métricas de stock, valorización e inventario por bodega y categoría.
3. **Frontend Unificado (`apps/web` — Estética Nero Portoro & Oro 24K):**
   - **Vista Admin Carlitos (`/admin`):**
     - **KPIs en vivo:** Stock total (unidades), valorización total (costo / detalle / mayorista en CLP), alertas de bajo stock/agotados, margen promedio detalle vs. mayorista y alertas de enfriamiento viral.
     - **Filtros combinados:** Categoría dinámica (desde BD), sucursal, estado de stock/ofertas y búsqueda instantánea por SKU o nombre.
     - **Gestión de inventario y precios:** CRUD de productos, edición de precios detalle/mayorista/costo y oferta semanal, más modal de ajuste/transferencia atómica sobre `stock_ledger`.
   - **Vitrina Pública (`/`)**: misma vitrina actual conectada en vivo a la API (manteniendo el selector de tema Carlitos / Mayte sobre una sola fuente de datos).

### 1.3 Fuera de Alcance (Non-Goals Fase 1)
- Pasarela de pagos online o checkout transaccional completo.
- Facturación electrónica SII o contabilidad tributaria.
- Microservicios distribuidos, Kubernetes o colas Kafka (se mantiene monolito modular).
- Contenedor PostgreSQL local duplicado (prohibido por invariante `hermes-server-ops`).

---

## 2. Arquitectura del Sistema

### 2.1 Patrón y Principios
- **Patrón:** Monolito Modular con Arquitectura Hexagonal (*Ports & Adapters*, según `02-Patrones/Agente Hexagonal.md`).
- **Invariantes clave:**
  - El saldo de stock nunca se sobrescribe manualmente: toda variación pasa por un movimiento append-only en `stock_ledger`.
  - El precio mayorista no puede superar el precio detalle (`wholesalePriceClp <= retailPriceClp`), validado en dominio y en BD.
  - Dominio puro sin dependencias de HTTP ni PostgreSQL; la UI nunca invoca SQL ni muta estado directo.

### 2.2 Diagrama de Flujo y Componentes
```mermaid
flowchart TD
    WEB_ADMIN["Frontend React (/admin + Vitrina /)
    Tokens: Nero Portoro & Oro 24K"] -->|HTTP JSON + Zod DTOs| API["Fastify Driving Adapters (/api/v1)"]
    API -->|Validation| CONTRACTS["packages/contracts (Zod Schemas)"]
    API -->|Calls Driving Port| UC["Application Use Cases
    (Inventory, Pricing, Metrics)"]
    UC -->|Enforces Invariants| DOM["Pure Domain Layer
    (Product, StockMovement, Margin)"]
    UC -->|Outbound Port| REPO["Postgres Repository Adapter (pg Pool <= 10)"]
    REPO -->|ACID Transactions| PG[("PostgreSQL CT100
    192.168.3.150:5432")]
```

### 2.3 Estructura Propuesta
```text
emporio-project/
├── packages/
│   └── contracts/           # Esquemas Zod compartidos (DTOs API <-> Web)
├── apps/
│   ├── api/                 # Backend Fastify + Arquitectura Hexagonal
│   │   └── src/
│   │       ├── domain/      # Entidades, Value Objects e invariantes puras
│   │       ├── application/ # Puertos (in/out) y casos de uso
│   │       └── infrastructure/
│   │           ├── http/    # Controladores Fastify + OpenAPI
│   │           └── persistence/ # Adaptadores PostgreSQL + migraciones
│   └── web/                 # Frontend React + Vite + Tailwind
│       └── src/
│           ├── hooks/       # Custom Hooks desacoplados (estado/I-O)
│           ├── components/  # Componentes presentacionales (Nero Portoro/Oro)
│           └── pages/       # Vitrina (/) y Admin Carlitos (/admin)
└── sql/
    ├── schema_and_rules.sql # Esquema base existente
    └── migrations/          # Migraciones incrementales (categorías, costos, índices)
```

---

## 3. Stack Tecnológico y Contratos

| Capa | Tecnología | Justificación |
| :--- | :--- | :--- |
| **Runtime & Lenguaje** | Node.js v26 + TypeScript estricto | Contratos compartidos de punta a punta y runtime ya instalado |
| **Backend API** | Fastify + Zod (`packages/contracts`) | Bajo overhead de RAM para CT100 y validación estricta en fronteras |
| **Base de Datos** | PostgreSQL en CT100 (`192.168.3.150:5432`) + `pg` (pool máx. 10) | Reutiliza instancia `CORE_24_7` existente con transacciones ACID y PL/pgSQL |
| **Frontend** | React + Vite + Tailwind CSS | Custom hooks desacoplados (`Agente React.md`) + tokens de `tokens.css` |
| **Testing** | Vitest (`domain`, `use-cases`, `api.inject`) | TDD en dominio puro e integración HTTP sin fragilidad |
| **Deploy** | `Dockerfile` multi-stage (`USER node`) | Despliegue limpio en CT100 sin duplicar PostgreSQL |

*Alternativa evaluada:* Python **FastAPI + Pydantic v2** en backend (alineado con Hermes). Se prioriza TypeScript + Fastify para compartir esquemas Zod directo con React sin doble mantención de tipos.

---

## 4. Extensión de Base de Datos (Delta sobre `sql/schema_and_rules.sql`)

1. **`categories`**: `id UUID PK`, `slug VARCHAR(60) UNIQUE`, `name VARCHAR(100)`, `sort_order INTEGER`, `created_at TIMESTAMPTZ`.
2. **Nuevas columnas en `products`**:
   - `category_id UUID REFERENCES categories(id)`
   - `description TEXT`
   - `cost_price INTEGER NOT NULL DEFAULT 0`
   - `previous_retail_price INTEGER`
   - `wholesale_min_qty INTEGER NOT NULL DEFAULT 6`
   - `wholesale_rule VARCHAR(80) NOT NULL DEFAULT '6+ un. o Caja'`
   - `is_offer BOOLEAN NOT NULL DEFAULT FALSE`, `offer_badge VARCHAR(40)`
   - `low_stock_threshold INTEGER NOT NULL DEFAULT 20`
   - `is_active BOOLEAN NOT NULL DEFAULT TRUE`
   - `version INTEGER NOT NULL DEFAULT 1`, `updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()`
3. **Índices y Vistas:**
   - Índices en `products(category_id)`, `stock_ledger(warehouse_id, product_id, created_at DESC)`.
   - Vista `vw_catalog_admin_summary` con columnas explícitas (stock por bodega, valorización costo/retail/mayorista, margen % y velocidad viral).

---

## 5. Contratos API REST (`/api/v1`)

- `GET /api/v1/health` — Salud de API y conexión PostgreSQL.
- `GET /api/v1/categories` / `POST /api/v1/categories` — Listado con conteo de SKUs y creación.
- `GET /api/v1/inventory/metrics?warehouseId=` — KPIs globales (stock total, valorización CLP, SKUs críticos, margen promedio, alertas de enfriamiento viral).
- `GET /api/v1/products?category=&search=&status=&warehouseId=&offerOnly=` — Catálogo filtrado con stock calculado desde `stock_ledger`.
- `POST /api/v1/products` — Alta de SKU + stock inicial transaccional en `stock_ledger`.
- `PATCH /api/v1/products/:id` — Actualización de precios/categoría/oferta con control `version`.
- `POST /api/v1/stock/movements` — Ajuste o transferencia inter-sucursal atómica (`INBOUND_RECEPTION`, `ADJUSTMENT`, `TRANSFER`).
- `GET /api/v1/stock/movements?productId=&limit=` — Bitácora reciente de movimientos.

---

## 6. Roadmap de Ejecución

1. **Hito 1 — BD & Contratos:** Migración incremental sobre `sql/schema_and_rules.sql`, seed de los 8 SKUs iniciales y `packages/contracts` (Zod).
2. **Hito 2 — Dominio & API (`apps/api`):** Entidades/invariantes con TDD (Vitest), casos de uso hexagonales, adaptador `pg` y rutas Fastify.
3. **Hito 3 — Frontend Admin & Vitrina (`apps/web`):** Panel `/admin` con KPIs, filtros por categoría/bodega/estado, tabla de precios/inventario, modales de movimiento de stock y vitrina `/` conectada.
4. **Hito 4 — Verificación & Empaquetado:** Tests end-to-end contra API/BD, verificación visual en navegador con tokens Nero Portoro/Oro y `Dockerfile` listo para CT100.
