# Deep-Spec: Radiografía de Falencias Operativas y Técnicas — Mayte Emporio (Carlos Ortega)

> **Fuentes auditadas:** Entrevistas en *Iván Martínez TV* (`WiJzDq586xc`), *Emprendedor Chile / François Pouzet* (`-HuzKt7t4eE`), docuserie *Fracaso y Gloria* (`@Fracasoygloria`), canal `@Carlitos_Emporio/shorts` y presencia operativa en sucursales (Alameda 2432, Santiago; Manuel Rodríguez 1232, Temuco).

---

## 1. Radiografía de Datos Duros del Negocio

| Dimensión | Dato Verificado / Actualizado | Implicancia Técnica / Operativa |
| :--- | :--- | :--- |
| **Volumen de Importación** | Pico de **20 contenedores por mes** en los últimos 2 meses (~5 por semana; ~1 contenedor por día hábil) | Operación de descarga diaria e ininterrumpida; el registro en papel genera un cuello de botella crítico todos los días. |
| **Dotación de Personal** | >65 empleados reportados en prensa (~47 en Santiago, ~18 en Temuco; en expansión) | Alta dependencia de mano de obra intensiva; riesgo elevado de pérdida interna y descoordinación. |
| **Sucursales Físicas** | 2 puntos principales (Santiago Centro y Temuco) | Requiere modelo multi-bodega (`warehouses`) y órdenes de transferencia en tránsito (`stock_transfers`). |
| **Política de Bodegaje y Ciclo Viral** | Rotación ultra-rápida por decaimiento abrupto de tendencias (*viral decay*: de 1.000 un/día a 10 un/día en una semana) | El stock que no se liquida durante la ventana viral se convierte en capital inmovilizado que ocupa espacio crítico para los 5 contenedores de la semana siguiente. |
| **Canal de Adquisición** | 100% orgánico/viral (TikTok, Instagram >600k seguidores, Shorts) | Picos de demanda explosivos y efímeros; requiere alertas automáticas de velocidad de venta en lugar de marketing tradicional. |
| **Madurez Digital** | Cero e-commerce transaccional; Shorts subidos crudos desde el móvil (títulos por defecto con la fecha del día, ej. *"20 de julio de 2026"*) | El dueño opera 100% desde el teléfono celular con mínima configuración técnica. |

---

## 2. Las 6 Falencias Críticas Detectadas (Puntos Ciegos del Prospecto)

### Falencia 1: Ceguera en Recepción (20 Contenedores/Mes) y Tránsito Inter-Sucursal
- **Evidencia:** Recibir hasta 20 contenedores mensuales (~1 cada día hábil) con planilla de papel y lápiz mientras se abastece a **Santiago** y **Temuco**.
- **El punto de fuga:** Sin un cálculo automático de embalaje (`bultos × factor = unidades`) ni un estado formal de mercadería en tránsito (`IN_TRANSIT`), nadie sabe con exactitud si un bulto faltante no llegó de China, se contó mal en el andén o se extravió en el transporte.
- **Documento técnico asociado:** [app-movil-boletas-recepcion.md](file:///C:/Users/lolpl/.gemini/antigravity/brain/2bad92c8-f794-44ba-a7e0-7b2cbf801038/app-movil-boletas-recepcion.md).

### Falencia 2: Cuello de Botella en Piso de Venta y Captura de Demanda
- **Evidencia:** Venta presencial masiva en Alameda 2432 con filas extensas en pasillos, cajas y puerta de salida.
- **El punto de fuga:** Clientes que abandonan la fila por demora y falta de visibilidad del stock disponible mientras esperan.
- **Documento técnico asociado:** [estructura-html-penpot-catalogo.md](file:///C:/Users/lolpl/.gemini/antigravity/brain/2bad92c8-f794-44ba-a7e0-7b2cbf801038/estructura-html-penpot-catalogo.md).

### Falencia 3: Curva de Muerte del Producto Viral (De 1.000 a 10 unidades/día)
- **Evidencia:** Las novedades importadas viven de la tendencia en TikTok. Un artículo puede vender 1.000 unidades diarias en su pico y desplomarse a 10 diarias pocos días después.
- **El punto de fuga:** Con papel y lápiz no hay métrica de velocidad de rotación diaria. Cuando se detecta a ojo que un producto se enfrió, ya ocupa espacio de bodega necesario para el contenedor del día siguiente.
- **Documento técnico asociado:** [reglas-negocio-plsql.md](file:///C:/Users/lolpl/.gemini/antigravity/brain/2bad92c8-f794-44ba-a7e0-7b2cbf801038/reglas-negocio-plsql.md).

### Falencia 4: Riesgo de Merma Interna, "Robo Hormiga" y Validación Lenta de Boletas
- **Evidencia:** Revisión manual de boletas de papel contra bolsas físicas en la puerta de salida y apertura constante de bultos cerrados (*Master Cartons*) en pasillos.
- **El punto de fuga:** El control visual de boletas en papel es lento y vulnerable al "carrusel de boletas" (intentar retirar mercadería dos veces con el mismo comprobante) o a errores de conteo entre cajas y unidades sueltas.
- **Documento técnico asociado:** [app-movil-boletas-recepcion.md](file:///C:/Users/lolpl/.gemini/antigravity/brain/2bad92c8-f794-44ba-a7e0-7b2cbf801038/app-movil-boletas-recepcion.md).

### Falencia 5: Pérdida del Mercado Mayorista de Regiones (Sin Catálogo B2B Digital)
- **Evidencia:** Alcance nacional en redes sociales pero restricción de venta presencial únicamente en Santiago y Temuco.
- **El punto de fuga:** Comerciantes de otras regiones no tienen una vidriera web conectada al stock real para pedir bultos cerrados por despacho.
- **Documento técnico asociado:** [estructura-html-penpot-catalogo.md](file:///C:/Users/lolpl/.gemini/antigravity/brain/2bad92c8-f794-44ba-a7e0-7b2cbf801038/estructura-html-penpot-catalogo.md).

### Falencia 6: Sobrecarga Operativa sobre el Fundador (Mantenerlo en Foco Comercial)
- **Evidencia:** El principal activo comercial de Mayte Emporio es la imagen y carisma de Carlos Ortega en redes sociales. La audiencia compra porque le gusta verlo a él mostrando mercadería.
- **Abordaje técnico (Automatización Silenciosa):** El sistema no debe encerrar a Carlos frente a un computador administrativo. Debe liberarle tiempo mediante automatizaciones que trabajen por detrás y le envíen resúmenes listos a su teléfono (por ejemplo: *"Carlos, hoy entraron 850 bultos sin diferencias; graba un TikTok de estos 3 productos porque bajaron su ritmo de venta y quedan 40 cajas en bodega"*).

---

## 3. Explicación Paso a Paso de la Estrategia de Implementación

Para no abrumar la operación del negocio, el sistema se divide en tres etapas conectadas entre sí:

```mermaid
flowchart TD
    Dolor1["Etapa 1: Entrada de Camiones
    (20 contenedores/mes)"] -->|Se resuelve con| Mod1["Calculadora Móvil de Recepción
    Convierte bultos a unidades automáticamente"]
    Dolor2["Etapa 2: Filas y Control de Puerta
    (Local Alameda y Temuco)"] -->|Se resuelve con| Mod2["Escáner de Boletas y Catálogo en Vivo
    Revisión rápida en puerta con fotos del producto"]
    Dolor3["Etapa 3: Stock que se Enfría
    (De 1.000 a 10 ventas/día)"] -->|Se resuelve con| Mod3["Reglas Automáticas en Base de Datos
    Detecta baja de ventas y sugiere liquidar a regiones"]
```

### ¿Qué significa cada etapa en simple?
1. **Etapa 1 (Al bajar del camión):** En vez de anotar en un papel, el bodeguero ingresa en el teléfono *"Llegaron 10 bultos del producto X"*. El sistema multiplica solo cuántas unidades vienen adentro y actualiza la bodega al instante.
2. **Etapa 2 (Dentro de la tienda y en la puerta):** Los clientes pueden mirar desde su celular qué hay disponible en la tienda mientras hacen la fila. Al salir, el guardia escanea el código de la boleta con su teléfono y ve en pantalla las fotos grandes de lo que el cliente compró, evitando robos y agilizando la puerta.
3. **Etapa 3 (Liquidación inteligente):** La base de datos vigila qué productos se están dejando de vender rápido y le avisa automáticamente a Carlos por WhatsApp qué mercadería tiene que promocionar hoy en sus videos o vender por mayor a regiones para vaciar el galpón antes de que llegue el siguiente contenedor.
