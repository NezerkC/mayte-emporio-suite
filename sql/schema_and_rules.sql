-- =============================================================================
-- MAYTE EMPORIO — POSTGRESQL SCHEMA & PL/pgSQL BUSINESS RULES
-- Architecture: Modular Monolith / Local-First Sync / Multi-Warehouse
-- =============================================================================

-- 1. Products & Hierarchical Packaging Units
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    photo_url TEXT,
    retail_price INTEGER NOT NULL DEFAULT 0,
    wholesale_price INTEGER NOT NULL DEFAULT 0,
    base_unit VARCHAR(20) NOT NULL DEFAULT 'UNIT',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE packaging_units (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    unit_name VARCHAR(50) NOT NULL, -- 'MASTER_CARTON', 'INNER_BOX', 'UNIT'
    conversion_factor INTEGER NOT NULL CHECK (conversion_factor > 0),
    barcode VARCHAR(100) UNIQUE,
    is_default_intake BOOLEAN NOT NULL DEFAULT FALSE
);

-- 2. Multi-Warehouse (Santiago / Temuco) & In-Transit Transfers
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

-- 3. Inbound Shipments & Transport Manifests
CREATE TABLE shipments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    identifier VARCHAR(100) NOT NULL UNIQUE,
    status VARCHAR(30) NOT NULL DEFAULT 'PLANNED',
    expected_arrival DATE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE shipment_manifest_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    shipment_id UUID NOT NULL REFERENCES shipments(id) ON DELETE CASCADE,
    product_id UUID NOT NULL REFERENCES products(id),
    expected_packages INTEGER NOT NULL CHECK (expected_packages >= 0),
    packaging_unit_id UUID NOT NULL REFERENCES packaging_units(id),
    checklist_status VARCHAR(20) NOT NULL DEFAULT 'PENDING' -- 'COMPLETE', 'PARTIAL', 'MISSING'
);

CREATE TABLE reception_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    shipment_id UUID NOT NULL REFERENCES shipments(id),
    warehouse_id UUID NOT NULL REFERENCES warehouses(id),
    operator_name VARCHAR(100) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'OPEN',
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    closed_at TIMESTAMPTZ
);

CREATE TABLE intake_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES reception_sessions(id) ON DELETE CASCADE,
    product_id UUID NOT NULL REFERENCES products(id),
    packaging_unit_id UUID NOT NULL REFERENCES packaging_units(id),
    packages_counted INTEGER NOT NULL DEFAULT 1 CHECK (packages_counted > 0),
    captured_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Immutable Stock Ledger
CREATE TABLE stock_ledger (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    warehouse_id UUID NOT NULL REFERENCES warehouses(id),
    product_id UUID NOT NULL REFERENCES products(id),
    quantity_base_units INTEGER NOT NULL,
    movement_type VARCHAR(50) NOT NULL, -- 'INBOUND_RECEPTION', 'TRANSFER_OUT', 'TRANSFER_IN', 'POS_SALE'
    reference_id UUID NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 5. Door Receipt Verification (Anti-Carousel)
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

-- 6. Batched First-Party Telemetry Events
CREATE TABLE customer_interest_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_token VARCHAR(64) NOT NULL,
    customer_segment VARCHAR(20) NOT NULL DEFAULT 'RETAIL',
    region_code VARCHAR(30),
    product_id UUID REFERENCES products(id),
    event_type VARCHAR(40) NOT NULL, -- 'VIEW_PRODUCT', 'ADD_TO_CART', 'CART_ABANDON', 'SEARCH'
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- PL/pgSQL FUNCTIONS & ANALYTICAL VIEWS
-- =============================================================================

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
    SELECT conversion_factor INTO v_conversion_factor
    FROM packaging_units
    WHERE id = p_packaging_unit_id AND product_id = p_product_id;

    IF v_conversion_factor IS NULL THEN
        RAISE EXCEPTION 'Packaging factor not found for product %', p_product_id;
    END IF;

    v_total_base_units := p_packages_counted * v_conversion_factor;

    INSERT INTO intake_events (
        session_id, product_id, packaging_unit_id, packages_counted
    ) VALUES (
        p_session_id, p_product_id, p_packaging_unit_id, p_packages_counted
    );

    INSERT INTO stock_ledger (
        warehouse_id, product_id, quantity_base_units, movement_type, reference_id
    ) VALUES (
        p_warehouse_id, p_product_id, v_total_base_units, 'INBOUND_RECEPTION', p_session_id
    );

    RETURN v_total_base_units;
END;
$$;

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
        COALESCE(SUM(ABS(quantity_base_units)) FILTER (
            WHERE movement_type = 'POS_SALE' 
              AND created_at >= NOW() - INTERVAL '24 hours'
        ), 0) AS sold_last_24h,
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
    CASE 
        WHEN v.avg_daily_prev_3d > 0 THEN 
            ROUND(((v.sold_last_24h - v.avg_daily_prev_3d) / v.avg_daily_prev_3d) * 100, 1)
        ELSE 0 
    END AS velocity_change_pct,
    CASE 
        WHEN v.sold_last_24h > 0 THEN ROUND(s.current_stock_units::NUMERIC / v.sold_last_24h, 1)
        ELSE 999 
    END AS days_to_clear_stock
FROM stock_summary s
JOIN products p ON p.id = s.product_id
LEFT JOIN sales_velocity v ON v.warehouse_id = s.warehouse_id AND v.product_id = s.product_id;
