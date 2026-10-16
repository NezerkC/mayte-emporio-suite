# Mayte Emporio — Logistics, Receipt Audit & Wholesale Telemetry Suite

A Local-First operational suite and database architecture designed for high-velocity container import businesses (~20 containers/month) operating across multiple branches (Santiago & Temuco).

## Architecture Overview

Built around a **Modular Monolith with Hexagonal Architecture** and **PostgreSQL (PL/pgSQL)** for atomic multi-unit packaging conversions (`Master Carton -> Inner Box -> Base Unit`) and viral sales velocity tracking:

1. **Inbound Container Reception (`demos/demo-recepcion-camiones.html`)**:
   - Transport manifest checklist (`COMPLETE`, `PARTIAL` via native `indeterminate` state, `MISSING`).
   - 15-second fast SKU onboarding for unmapped Chinese carton codes (`ITEM NO: YJW-9982`) with single-photo capture at the unloading dock that automatically propagates to the door guard and online catalog.
   - Continuous `<50ms` barcode/HID scanner mode.
2. **Door Guard Visual Receipt Scanner (`demos/demo-revision-boletas-puerta.html`)**:
   - Displays large product visuals of paid items on the guard's mobile device to spot unpaid merchandise in bags/carts immediately.
   - Anti-carousel receipt burn (`PENDING_EXIT` -> `CLEARED_AT_DOOR`) to prevent receipt reuse fraud.
3. **Live Catalog, Smart Cart & Batch Telemetry (`demos/demo-catalogo-stock-telemetria.html`)**:
   - Dual-mode catalog (In-Store Queue Retail vs. Regional Wholesale by Master Carton).
   - Client-side batching queue (`Batch Buffer`) for first-party intent telemetry (`VIEW_PRODUCT`, `ADD_TO_CART`, `CART_ABANDON`) to protect PostgreSQL connection pools during viral TikTok traffic spikes.
   - Domain-driven targeted offers triggered automatically upon high product views or cart abandonment.

## Project Structure

- `demos/`: Interactive HTML5/Tailwind CSS prototypes with cross-module `localStorage` synchronization.
- `sql/schema_and_rules.sql`: PostgreSQL DDL schema, multi-warehouse transfer state machine (`stock_transfers`), atomic intake conversion function (`register_container_intake`), and viral decay detection view (`vw_product_viral_velocity`).
- `docs/`: Technical architecture blueprints, deep-spec operational audit, and Penpot base templates.

## Running Locally

```bash
python -m http.server 8080 --directory demos
```

Open `http://127.0.0.1:8080` in your browser.
