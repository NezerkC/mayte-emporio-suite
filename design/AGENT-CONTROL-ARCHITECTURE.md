# Agent-Controllable Application Architecture (MCP & WebMCP Blueprint)

## 1. Executive Summary
This document defines the architectural blueprint ("Recipe Book") to make a web application (such as **Carlitos Emporio** / **Mayte Emporio** or an icon/frontend studio) **100% controllable and observable by Antigravity** as a program rather than only through free-text chat.

---

## 2. Industry State of the Art (2026)

Instead of fragile screen-scraping or raw DOM clicking, modern agent-native applications expose a **deterministic contract layer** split into three primitives standardized by the **Model Context Protocol (MCP)** and emerging **WebMCP (`navigator.modelContext`)** in Chromium:

| Layer | Classic Web Equivalent | Agent-Native Equivalent (MCP) | Purpose |
| :--- | :--- | :--- | :--- |
| **1. Map & Context (Read)** | `sitemap.xml` / `robots.txt` / GraphQL Query | **MCP Resources** (`app://state`, `app://sitemap`, `app://catalog`) | Gives the agent instant visibility into routes, active view, component tree, and live store state without guessing. |
| **2. Actions & Control (Write)** | REST `POST/PATCH` / Frontend Event Handlers | **MCP Tools** (`set_brand_theme`, `filter_catalog`, `upsert_product_offer`, `export_svg_icon`) | Strongly-typed JSON Schema functions that execute frontend/backend state transitions deterministically. |
| **3. Recipe Book (Workflows)** | User Manual / Runbooks | **MCP Prompts & `AGENTS.md`** | Pre-packaged multi-step instructions teaching the agent how to combine Resources and Tools to achieve business goals. |

---

## 3. What Are "Frontend Functions" in an Agent-Native App?

When we talk about exposing **frontend functions** to the agent, we mean decoupling UI actions from mouse clicks so they can be triggered either by a human clicking a button OR by the agent invoking a tool over WebSockets / BroadcastChannel / MCP:

1. **Navigation & View Control:**
   - `switchBrandTheme(brand: "carlitos" | "mayte")`
   - `navigateToSection(section: "offers" | "catalog")`
2. **Query & Filter State:**
   - `setCatalogFilter(category: "ALL" | "OFFERS" | "IN_STOCK" | string)`
   - `searchProductsBySkuOrName(query: string)`
3. **Domain Mutations (Inventory, Prices & Offers):**
   - `updateProductStock(sku: string, units: number, status: "IN_STOCK" | "LOW_STOCK" | "OUT_OF_STOCK")`
   - `updateDualPricing(sku: string, retailPriceClp: number, wholesalePriceClp: number)`
   - `toggleWeeklyOffer(sku: string, discountPercent: number, isActive: boolean)`

---

## 4. Reference Architecture Diagram

```mermaid
flowchart LR
    subgraph AGY ["Antigravity Agent (IDE / Voice)"]
        MCP_CLIENT["MCP Client"]
    end

    subgraph BRIDGE ["App MCP Server (Node/TS or Python)"]
        RES["MCP Resources (GraphQL / Sitemap / State)"]
        TOOLS["MCP Tools (Validated JSON Schema Actions)"]
        PROMPTS["MCP Prompts (Recipe Book)"]
    end

    subgraph APP ["Frontend & Backend (Chromium / Local Server)"]
        WS["WebSocket / SSE State Bus"]
        STORE["Application State (Catalog, Theme, Icons)"]
        PENPOT["Penpot / Hermes Server (192.168.3.3:8000)"]
    end

    MCP_CLIENT <-->|"JSON-RPC (stdio / SSE)"| BRIDGE
    RES <-->|"Introspects"| STORE
    TOOLS -->|"Dispatches Commands"| WS
    WS -->|"Mutates UI Live"| STORE
    TOOLS -.->|"Syncs Assets"| PENPOT
```

---

## 5. Minimal MCP Server Template for Your Framework (TypeScript)

To register your application in Antigravity (`mcp_config.json`), create an MCP server that exposes your **Sitemap/State (Resources)**, **Frontend/Backend Actions (Tools)**, and **Recipes (Prompts)**:

```typescript
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import fs from "node:fs/promises";

const server = new McpServer({
  name: "emporio-app-controller",
  version: "1.0.0",
});

// 1. RESOURCE: Application Sitemap & Capability Manifest (The "robots.md / sitemap" for AI)
server.resource(
  "app-sitemap",
  "app://sitemap",
  async (uri) => ({
    contents: [{
      uri: uri.href,
      mimeType: "application/json",
      text: JSON.stringify({
        brands: ["carlitos", "mayte"],
        views: ["design/landing/carlitos-emporio.html", "design/landing/mayte-emporio.html"],
        dataContract: "design/landing/catalog-data.json",
        capabilities: ["switch_brand", "filter_catalog", "update_stock", "update_prices", "manage_offers"]
      }, null, 2)
    }]
  })
);

// 2. TOOL: Deterministic Action to Update Stock, Prices or Offers
server.tool(
  "update_product_price_and_stock",
  "Updates live stock units, retail price (por menor), wholesale price (por mayor), or offer status for a SKU",
  {
    sku: z.string().describe("Product SKU, e.g., MYT-TH500-BK"),
    stockUnits: z.number().int().nonnegative().optional(),
    retailPriceClp: z.number().int().positive().optional(),
    wholesalePriceClp: z.number().int().positive().optional(),
    offerDiscountPercent: z.number().int().min(0).max(90).optional()
  },
  async ({ sku, stockUnits, retailPriceClp, wholesalePriceClp, offerDiscountPercent }) => {
    const raw = await fs.readFile("design/landing/catalog-data.json", "utf-8");
    const data = JSON.parse(raw);
    const item = data.catalog.find((p: any) => p.sku === sku);
    if (!item) {
      return { content: [{ type: "text", text: `SKU ${sku} not found.` }], isError: true };
    }
    if (stockUnits !== undefined) {
      item.stockUnits = stockUnits;
      item.stockStatus = stockUnits === 0 ? "OUT_OF_STOCK" : stockUnits <= 20 ? "LOW_STOCK" : "IN_STOCK";
      item.stockLabel = stockUnits === 0 ? "AGOTADO TEMPORALMENTE" : `EN STOCK: ${stockUnits} un.`;
    }
    if (retailPriceClp !== undefined) item.retailPriceClp = retailPriceClp;
    if (wholesalePriceClp !== undefined) item.wholesalePriceClp = wholesalePriceClp;
    if (offerDiscountPercent !== undefined) {
      item.isOffer = offerDiscountPercent > 0;
      item.offerBadge = offerDiscountPercent > 0 ? `-${offerDiscountPercent}% OFERTA` : null;
    }
    await fs.writeFile("design/landing/catalog-data.json", JSON.stringify(data, null, 2), "utf-8");
    return { content: [{ type: "text", text: `Updated ${sku} successfully.` }] };
  }
);

const transport = new StdioServerTransport();
await server.connect(transport);
```

---

## 6. Connecting to Penpot on Hermes Server (`192.168.3.3`)

Per the `hermes-server-ops` contract:
- **Hermes Orchestrator:** `http://192.168.3.3:8000`
- **Start Penpot On-Demand (respecting the 8 GB RAM semaphore):**
  ```powershell
  Invoke-RestMethod -Method Post -Uri "http://192.168.3.3:8000/services/penpot/start"
  ```
- **Lock Penpot during active frontend icon/component sessions:**
  ```powershell
  Invoke-RestMethod -Method Post -Uri "http://192.168.3.3:8000/services/penpot/lock" -ContentType "application/json" -Body '{"locked": true}'
  ```
