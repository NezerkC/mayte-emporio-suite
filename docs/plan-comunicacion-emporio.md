# Plan de comunicación: Mayte Emporio y Carlitos Emporio

## 1. Contexto

- **Un solo cliente, dos personas:** Carlos y Mayte son pareja y dirigen el negocio juntos. La decisión es de los dos.
- **Regla central:** cada mensaje debe darle su lugar a los dos. Si el mensaje solo le habla a uno, el otro lo siente como una propuesta que no es para él o ella.
- **Propuesta (Fase 1):** una vitrina digital de solo lectura con stock, precio por menor, precio por mayor y ofertas. No incluye carrito, pagos ni manifiestos.
- **Entregable que ya existe:** dos versiones visuales de la misma vitrina.
  - Carlitos: mármol negro y oro 24K ([`carlitos-emporio.html`](../design/landing/carlitos-emporio.html)).
  - Mayte: morado y rosado con mariposas y corazones en SVG ([`mayte-emporio.html`](../design/landing/mayte-emporio.html)).

## 2. Datos por verificar antes de enviar

| Dato | Estado | Acción |
| :--- | :--- | :--- |
| Instagram `@mayteemporio` | Salió de una búsqueda web | Confirmar que es la cuenta oficial y que tiene mensajes directos abiertos |
| WhatsApp +56 9 2114 5368 | Una sola fuente poco confiable | No usarlo hasta confirmarlo en una fuente oficial |
| Que Carlos Ortega sea "Carlitos de Mayte Emporio" | Sin confirmar | Tú dices que sí son pareja. Confirma el nombre antes de escribirlo en un mensaje |
| Correo electrónico | No hay uno público | No inventar. Usar Instagram como canal |

> Un nombre equivocado en el primer mensaje pesa más que cualquier diseño. Si no estás seguro, saluda a "equipo de Mayte Emporio".

## 3. Principios del mensaje

1. **Corto.** Un mensaje directo se lee en 10 segundos.
2. **Primero ellos, después tú.** Abre con algo concreto que viste de su negocio, no con tu currículum.
3. **Una sola pregunta.** Que la respuesta sea fácil: sí, no o "cuéntame más".
4. **Sin presión ni urgencia falsa.** No prometas resultados ni cifras que no puedas respaldar.
5. **Muestra, no expliques.** Un enlace a la vitrina vale más que un párrafo.
6. **Habla a los dos.** Nombra a ambos o usa "ustedes".

## 4. Secuencia

```mermaid
flowchart LR
    A["Mensaje 1: presentación corta"] -->|"sin respuesta en 3 días"| B["Mensaje 2: muestra la vitrina"]
    A -->|"responden"| D["Conversación"]
    B -->|"sin respuesta en 5 días"| C["Mensaje 3: cierre amable"]
    B -->|"responden"| D
    D --> E["Propuesta: vitrina Fase 1 para ambas marcas"]
```

Máximo **tres mensajes**. Si no hay respuesta después del tercero, se cierra sin insistir.

## 5. Mensajes

Todos usan marcadores entre corchetes. Reemplázalos antes de enviar.

### Mensaje 1: presentación (Instagram o WhatsApp)

> Hola, buenas. Mi nombre es Víctor Martínez, soy programador y vivo en Santiago.
>
> Vi sus entrevistas y su historia, y me llamó la atención cómo han hecho crecer el negocio juntos, Mayte y Carlos.
>
> Quería preguntarles algo simple: ¿tienen hoy una página donde sus clientes puedan ver el catálogo con el stock y los precios?

**Por qué funciona:** reconoce a los dos, es honesto sobre quién eres y termina en una pregunta que se responde con una palabra.

### Mensaje 2: mostrar la vitrina (si no responden)

> Hola de nuevo, Mayte y Carlos. No quiero molestarlos, solo dejarles algo concreto.
>
> Preparé un ejemplo de cómo se vería una vitrina para su negocio: muestra el stock, el precio por menor, el precio por mayor y las ofertas, sin carrito ni pagos.
>
> Hice dos versiones: una en negro y dorado, y otra en tonos morados y rosados. Pueden ver las dos aquí: [ENLACE_DEMO]
>
> Si les sirve, me cuentan qué cambiarían.

**Por qué funciona:** cada uno tiene "su" versión, y la pregunta final pide opinión, no compromiso.

### Mensaje 3: cierre amable (si siguen sin responder)

> Hola, última vez que les escribo para no ser pesado. Dejo el ejemplo por si más adelante les sirve: [ENLACE_DEMO].
>
> Les deseo mucho éxito con el negocio. Si algún día quieren conversar, aquí estoy.

### Variante breve, solo WhatsApp (una vez verificado el número)

> Hola, soy Víctor Martínez, programador. Armé un ejemplo de vitrina con stock, precios por menor y por mayor y ofertas para Mayte Emporio y Carlitos Emporio. ¿Se las puedo mostrar? [ENLACE_DEMO]

## 6. Mensajes de respaldo para cada uno

Úsalos cuando ya haya conversación, para que ninguno de los dos sienta que la propuesta es del otro.

**Para Carlos (si él responde primero):**

> Carlos, la versión en negro y oro está pensada para que se vea sólida y premium. Y la de Mayte es suya, con sus colores. Las dos muestran los mismos datos, así que se actualizan una sola vez.

**Para Mayte (si ella responde primero):**

> Mayte, la versión en morado y rosado la hice pensando en su estilo, con mariposas y corazones. Y la de Carlos conserva el negro y dorado. Las dos comparten el mismo catálogo, así que ninguna queda atrás.

## 7. Qué no hacer

- No escribir "tu empresa" ni "tu negocio" hablándole a uno solo.
- No ofrecer dos proyectos con dos precios. Es **un** proyecto con dos presentaciones visuales.
- No mandar el mensaje por tres canales a la vez.
- No adjuntar archivos pesados en el primer contacto: un enlace basta.
- No mencionar tu situación personal ni tu perfil. El foco es su negocio.

## 8. Antes de enviar (checklist)

- [ ] Confirmé el canal oficial (Instagram o WhatsApp).
- [ ] Confirmé cómo se llaman.
- [ ] El enlace de la demo abre en celular y sin errores.
- [ ] Sacar el verde de la vitrina de Mayte (pendiente de tu aprobación).
- [ ] Leí el mensaje en voz alta y se entiende en 10 segundos.

## 9. Decisiones abiertas

1. **¿La demo se aloja dónde?** Opciones: un enlace temporal desde tu servidor, o publicar los dos HTML en un hosting estático. Hermes no respondió en la última revisión, así que conviene revisar eso antes.
2. **¿Se usa el nombre completo en el saludo?** Depende de la verificación del punto 2.
3. **¿Quién recibe el primer mensaje?** Propuesta: escribirle a la cuenta del negocio, nombrando a los dos.
