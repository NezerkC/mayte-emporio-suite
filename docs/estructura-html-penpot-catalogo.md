# Estructura HTML Base para Penpot: Catálogo de Stock en Vivo y Telemetría de Demanda

> **Nota de Arquitectura (Telemetría Propia vs. Web Scraping):** Como tú eres el dueño del código de esta página web y de su base de datos, **no necesitas hacer *web scraping*** para saber qué busca la gente. El *scraping* se usa para extraer datos de sitios ajenos. En tu propio sitio implementas **Telemetría de Eventos Directa (First-Party Tracking)**: cada vez que un cliente toca un producto, filtra una categoría o consulta stock desde la fila del local, el navegador envía un evento JSON directo a tu tabla `customer_interest_events` en PostgreSQL.

---

## 1. Arquitectura de Captura de Intención de Compra

Cuando los clientes esperan en la fila de Alameda 2432 (escaneando un cartel QR en la pared: *"Mira el stock en vivo mientras avanzas en la fila"*) o cuando un comerciante de regiones entra desde TikTok, la página registra qué productos generan mayor interés en tiempo real:

```sql
-- Tabla para identificar público específico y productos más buscados en vivo
CREATE TABLE customer_interest_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_token VARCHAR(64) NOT NULL,
    customer_segment VARCHAR(20) NOT NULL DEFAULT 'RETAIL', -- 'RETAIL' (detalle) o 'WHOLESALE' (mayorista regiones)
    region_code VARCHAR(30), -- Ej: 'RM', 'ARAUCANIA', 'ANTOFAGASTA'
    product_id UUID REFERENCES products(id),
    event_type VARCHAR(40) NOT NULL, -- 'VIEW_STOCK', 'ADD_PREORDER', 'WHATSAPP_ALERT_OPTIN'
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

## 2. Plantilla HTML Genérica Lista para Iterar en Penpot

Esta estructura utiliza contenedores semánticos limpios (`Flexbox` y `CSS Grid`) con variables CSS (`Design Tokens`), ideal para recrear como componentes y *boards* dentro de **Penpot**. Incluye:
- Selector de perfil (**Compra en Local / Fila** vs. **Mayorista Regiones por Bulto**).
- Indicador de stock en tiempo real por sucursal (Santiago / Temuco).
- Pre-armado de pedido para acelerar el paso por caja.

```html
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Mayte Emporio — Stock en Vivo y Catálogo Mayorista</title>
  <style>
    :root {
      --bg-primary: #f8fafc;
      --surface-card: #ffffff;
      --text-main: #0f172a;
      --text-muted: #475569;
      --brand-primary: #dc2626;
      --brand-secondary: #f59e0b;
      --status-ok: #16a34a;
      --status-low: #ea580c;
      --radius-md: 12px;
      --spacing-md: 16px;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: system-ui, -apple-system, sans-serif;
    }

    body {
      background-color: var(--bg-primary);
      color: var(--text-main);
      padding-bottom: 90px;
    }

    /* Header y Selector de Sucursal / Modo */
    .top-bar {
      background: var(--text-main);
      color: #ffffff;
      padding: var(--spacing-md);
      position: sticky;
      top: 0;
      z-index: 10;
    }

    .top-bar__row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
    }

    .mode-switcher {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      background: #1e293b;
      padding: 4px;
      border-radius: 8px;
    }

    .mode-switcher__btn {
      padding: 10px;
      border: none;
      border-radius: 6px;
      font-weight: 700;
      cursor: pointer;
      background: transparent;
      color: #cbd5e1;
    }

    .mode-switcher__btn--active {
      background: var(--brand-primary);
      color: #ffffff;
    }

    /* Filtros Rápidos y Buscador */
    .filters-section {
      padding: var(--spacing-md);
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .search-input {
      width: 100%;
      padding: 14px;
      border: 2px solid #cbd5e1;
      border-radius: var(--radius-md);
      font-size: 1rem;
    }

    .category-pills {
      display: flex;
      gap: 8px;
      overflow-x: auto;
      padding-bottom: 4px;
    }

    .pill {
      padding: 8px 16px;
      background: var(--surface-card);
      border: 1px solid #cbd5e1;
      border-radius: 999px;
      white-space: nowrap;
      font-weight: 600;
      font-size: 0.9rem;
    }

    /* Grilla de Productos */
    .catalog-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(165px, 1fr));
      gap: var(--spacing-md);
      padding: 0 var(--spacing-md);
    }

    .product-card {
      background: var(--surface-card);
      border-radius: var(--radius-md);
      overflow: hidden;
      border: 1px solid #e2e8f0;
      display: flex;
      flex-direction: column;
    }

    .product-card__img-placeholder {
      height: 150px;
      background: #e2e8f0;
      display: flex;
      align-items: center;
      justify-content: center;
      position: relative;
      font-weight: 600;
      color: var(--text-muted);
    }

    .stock-badge {
      position: absolute;
      top: 8px;
      left: 8px;
      padding: 4px 8px;
      border-radius: 6px;
      font-size: 0.75rem;
      font-weight: 700;
      color: #ffffff;
    }

    .stock-badge--high { background: var(--status-ok); }
    .stock-badge--low { background: var(--status-low); }

    .product-card__body {
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      flex: 1;
    }

    .product-card__title {
      font-size: 0.95rem;
      font-weight: 700;
      line-height: 1.2;
    }

    .price-tier {
      background: #f1f5f9;
      padding: 6px 8px;
      border-radius: 6px;
      font-size: 0.8rem;
    }

    .price-tier strong {
      display: block;
      font-size: 1rem;
      color: var(--brand-primary);
    }

    .btn-add {
      margin-top: auto;
      width: 100%;
      padding: 12px;
      background: var(--text-main);
      color: #ffffff;
      border: none;
      border-radius: 8px;
      font-weight: 700;
      cursor: pointer;
    }

    /* Barra Flotante Inferior (Pre-Ticket QR para Caja o Despacho Regiones) */
    .bottom-Checkout-bar {
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      background: var(--brand-primary);
      color: #ffffff;
      padding: 14px var(--spacing-md);
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-weight: 700;
    }

    .bottom-Checkout-bar__cta {
      background: #ffffff;
      color: var(--brand-primary);
      border: none;
      padding: 10px 16px;
      border-radius: 8px;
      font-weight: 800;
      cursor: pointer;
    }
  </style>
</head>
<body>

  <!-- Barra Superior -->
  <header class="top-bar">
    <div class="top-bar__row">
      <h1>MAYTE EMPORIO</h1>
      <span>📍 Sucursal: Alameda 2432</span>
    </div>
    <div class="mode-switcher">
      <button class="mode-switcher__btn mode-switcher__btn--active" onclick="trackSegment('RETAIL')">
        Estoy en la Tienda (Detalle)
      </button>
      <button class="mode-switcher__btn" onclick="trackSegment('WHOLESALE')">
        Compra por Bulto (Regiones)
      </button>
    </div>
  </header>

  <!-- Buscador y Categorías -->
  <section class="filters-section">
    <input 
      type="search" 
      class="search-input" 
      placeholder="Buscar producto visto en TikTok..." 
      oninput="trackSearch(this.value)"
    />
    <div class="category-pills">
      <span class="pill">🔥 Recién Bajados del Camión</span>
      <span class="pill">📦 Liquidación por Bulto</span>
      <span class="pill">🏠 Hogar y Cobertores</span>
      <span class="pill">🧸 Juguetes</span>
    </div>
  </section>

  <!-- Grilla de Stock en Vivo -->
  <main class="catalog-grid">
    <!-- Card 1 -->
    <article class="product-card" data-product-id="prod-001">
      <div class="product-card__img-placeholder">
        <span class="stock-badge stock-badge--high">Disponible: 42 Bultos</span>
        [Foto Producto]
      </div>
      <div class="product-card__body">
        <h2 class="product-card__title">Cobertor Chiporro 2 Plazas</h2>
        <div class="price-tier">
          Detalle: <strong>$12.990 c/u</strong>
          Mayorista (Bulto 20 un.): <strong>$8.500 c/u</strong>
        </div>
        <button class="btn-add" onclick="addToPreOrder('prod-001')">
          + Agregar a mi Pre-Boleta
        </button>
      </div>
    </article>

    <!-- Card 2 -->
    <article class="product-card" data-product-id="prod-002">
      <div class="product-card__img-placeholder">
        <span class="stock-badge stock-badge--low">¡Últimas 15 Unidades!</span>
        [Foto Producto]
      </div>
      <div class="product-card__body">
        <h2 class="product-card__title">Set Termo Acero Viral TikTok</h2>
        <div class="price-tier">
          Detalle: <strong>$4.990 c/u</strong>
          Mayorista (Bulto 50 un.): <strong>$2.990 c/u</strong>
        </div>
        <button class="btn-add" onclick="addToPreOrder('prod-002')">
          + Agregar a mi Pre-Boleta
        </button>
      </div>
    </article>
  </main>

  <!-- Barra Inferior para Acelerar la Caja -->
  <footer class="bottom-Checkout-bar">
    <div>
      <div>Tu Pre-Pedido: 3 productos</div>
      <small>Muestra el QR en caja sin dictar productos</small>
    </div>
    <button class="bottom-Checkout-bar__cta">
      Generar QR para Caja
    </button>
  </footer>

  <!-- Script de Telemetría Propia (Sin Scraping) -->
  <script>
    function trackSegment(segment) {
      console.log('Evento Telemetría -> Segmento seleccionado:', segment);
      // POST /api/telemetry { event_type: 'SWITCH_SEGMENT', customer_segment: segment }
    }

    function trackSearch(query) {
      if (query.length < 3) return;
      console.log('Evento Telemetría -> Búsqueda en tienda:', query);
      // POST /api/telemetry { event_type: 'SEARCH_QUERY', query }
    }

    function addToPreOrder(productId) {
      console.log('Evento Telemetría -> Intención de compra directa:', productId);
      // POST /api/telemetry { event_type: 'ADD_PREORDER', product_id: productId }
    }
  </script>
</body>
</html>
```
