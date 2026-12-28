# Reglas Maestras para Videos Animados Virales 2D (TikTok / Reels / Shorts)

> **Referencias de estilo analizadas:**
> - `@thefilmsoat` (*TheFilmsOAT*, `1080×1920`, ~64 s): animación **2D cartoon con contornos negros marcados**, escenarios completos con profundidad (paredes con textura/color, pisos en perspectiva, luces cónicas, ventanas con cielo nocturno estrellado, cuadros y utilería) y **cortes cinematográficos multicámara** (plano general del cuarto → plano medio → primer plano cerrado de cara/ojos → contraplano).
> - `@jeidengo` (*Kevin y Leo*, `9:16`, ~56 s): narrativa de curiosidades/momentos de cultura pop y Marvel con **personajes 2D ilustrados/vectoriales**, paneles de colores vibrantes, fondo cósmico con rayos de luz, badges de ranking (`#5` a `#1`) y ritmo constante de historia.

Este documento es la **especificación obligatoria** para todos los videos generados en `videos-diarios` con **Edge TTS + FFmpeg + Whisper + HyperFrames (GSAP)**.

---

## 1. Prácticas Estrictamente Prohibidas (Errores que matan el video)

1. **PROHIBIDO usar imágenes estáticas generadas por IA** (ni pinturas JPG/PNG con zoom lento, ni fondos fotográficos). Todo el arte debe ser **2D vectorial / SVG / HTML / CSS animado en código**.
2. **PROHIBIDO hacer "diapositivas o tarjetas de dashboard flotando en un fondo negro vacío"**: un recuadro quieto con dos íconos en medio de la pantalla durante 7 segundos NO es animación viral. Cada escena debe tener **escenario 2D completo + personajes 2D actuando + cortes de cámara**.
3. **PROHIBIDO acelerar la voz (`+12%` o `+15%`) o recortar la respiración natural**: una voz atropellada cansa y no deja entender el dato.
4. **PROHIBIDO pegar o deformar los subtítulos**:
   - Prohibido usar fuentes genéricas del sistema (`Arial`, `Liberation Sans`).
   - Prohibido usar `text-stroke >= 8px` o `scale >= 1.20` con márgenes pequeños que junten palabras (`"ENINGLATERRA"`, `"YALL"`).
   - Prohibido mostrar errores fonéticos crudos de Whisper (*"Apopa"*, *"Tunes"*) en pantalla.
5. **PROHIBIDO invadir las zonas muertas de la interfaz de TikTok** (`y < 160 px`, `y > 1300 px`, `x > 950 px`).

---

## 2. Estilo Visual Obligatorio: Animación 2D Cartoon con Escenarios y Personajes

Cada video debe verse como un **corto animado 2D real**, construido 100% en SVG + HTML/CSS + GSAP:

### A. Escenarios 2D completos (Full-Bleed Environments)
Ninguna escena ocurre en el vacío. Cada escena construye un entorno 2D en capas:
- **Fondo arquitectónico o espacial:** paredes con iluminación cónica (lámparas/reflectores), ventanas hacia cielo nocturno con estrellas/luna, sala de cine, laboratorio, set de rodaje o paisaje multiversal con portales.
- **Piso en perspectiva (`y = 950 – 1450 px`):** baldosas/ajedrezado en perspectiva, tarima de estudio, suelo rocoso o plataforma luminosa donde **pisan** los personajes (regla de contacto: los personajes nunca flotan sin piso salvo que vuelen).
- **Utilería y atmósfera:** cuadros, pantallas, claquetas, mesas, consolas, rayos de luz, partículas y viñeta cinematográfica suave.

### B. Personajes 2D Cartoon Riggeados (Bold Black Outlines)
- **Trazo cartoon consistente:** contornos oscuros definidos (`stroke: #0b0d17`, grosor **`4 – 6 px`**, `stroke-linejoin: round`, `stroke-linecap: round`) y relleno plano con sombreado cel-shading (luz + sombra dura).
- **Anatomía expresiva por capas independientes (para animar con GSAP):**
  - `#head` (cabeza inclinable), `#eyes` (pupilas que miran al objeto + párpados que parpadean + cejas expresivas: sorpresa, enojo, intriga), `#mouth` (boca animada hablando / abriéndose en asombro), `#torso` (respiración / *squash & stretch*), `#arm-l` y `#arm-r` (brazos desfasados gesticulando o sosteniendo utilería), `#cape` o ropa secundaria.
- **Regla de actuación (`Acting`):**
  - Nunca mover todas las partes al mismo tiempo con la misma curva: **la cabeza guía, el cuerpo y los brazos siguen `0.06 – 0.12 s` después**.
  - Cambios de emoción con *anticipation → squash → nueva expresión → settle*.

---

## 3. Dirección de Cámara y Edición Multicámara (Estilo `@thefilmsoat` / `@jeidengo`)

Para que el video sea **muy movido**, cada dato o escena de `7 – 9 s` **SE DIVIDE EN 3 PLANOS (SHOTS) DE `1.8 – 3.0 s` CADA UNO**, más movimiento continuo interno:

1. **Plano 1 — Establecimiento / Acción (`Wide / Medium Shot`, ~2.5 s):**
   - Muestra el escenario 2D completo con el personaje entrando en acción (caminando, golpeando la claqueta, abriendo un portal) + badge `#5`..`#1` limpio arriba.
   - Cámara GSAP haciendo *push-in* suave (`scale: 1 → 1.08`) o paneo lateral.
2. **Plano 2 — Primer Plano de Reacción / Detalle (`Close-Up Cut`, ~2.5 s):**
   - **Corte directo de cámara** (o *whip-pan* de `0.18 s`) a un **primer plano grande** (cara/ojos/máscara ocupando el 60% del encuadre, o acercamiento extremo al objeto secreto).
3. **Plano 3 — Impacto / Panel Cómic (`Split Panel / Payoff`, ~2.5 s):**
   - Paneles divididos estilo cómic en diagonal, choque visual, gráfico animado gigante o *camera shake* (`x: ±10px`, `0.25 s`) en el remate del dato.

### Transiciones permitidas (siempre con causa visual, `0.16 – 0.30 s`)
- **Hard cut en movimiento (*Match Cut / Punch-In*):** cortar de plano general a primer plano justo en el gesto del personaje.
- **Whip-Pan horizontal/vertical:** barrido rápido (`x: 1080 → 0`, `0.20 s`, `expo.out`) con líneas de velocidad (*speed lines*).
- **Comic Wipe / Iris Portal:** apertura circular (`clip-path: circle(0% → 150%)`) desde un portal o reactor.
- **Dip / Flash Cut:** destello de `3–4 frames` al estallar energía o cambiar de universo.

---

## 4. Reglas de Voz y Ritmo Narrativo (Edge TTS + FFmpeg)

- **Duración objetivo del video:** **`50 – 65 segundos`** (el punto dulce comprobado de `@jeidengo` = `56 s` y `@thefilmsoat` = `64 s`).
- **Velocidad de voz NATURAL:**
  - Configurar Edge TTS entre **`-2%` y `+4%` (estándar recomendado: `+0%`)**.
  - **PROHIBIDO** usar `+10%`, `+15%` o más: hace que la voz suene ansiosa, artificial y difícil de seguir.
- **Respiración y pausas dramáticas:**
  - Mantener pausas naturales de **`0.30 – 0.45 s`** entre cada punto del ranking y antes de una revelación grande (*"…bajo un nombre ridículo: [pausa 0.3s] Apple Pie Uno."*).
  - **PROHIBIDO** aplicar `silenceremove` agresivo en medio de las frases; solo limpiar silencios muertos mayores a `0.55 s` al inicio o final del archivo.
- **Guion conversacional y emocional:**
  - Frases claras, vocabulario natural en español latino, ganchos emocionales o sorprendentes y cierre con pregunta directa a comentarios.

---

## 5. Reglas de Subtítulos Limpios y Legibles (Whisper + Guion)

Los subtítulos deben ser **impecables, cómodos de leer al instante y 0% raros**:

1. **Tipografía real empaquetada (`@font-face`):**
   - Usar **`Montserrat Black` (`900`)** o **`Montserrat ExtraBold` (`800`)** cargada desde `assets/fonts/Montserrat-Black.ttf`.
2. **Cero errores ortográficos en pantalla:**
   - Usar **Whisper (`faster-whisper`)** para obtener los tiempos reales (`start`, `end`) de cada palabra pronunciada, pero **alinear esos tiempos contra las palabras exactas del guion original** para que nombres propios, tildes y signos (`¿...?`, `¡...!`, `"Apple Pie 1"`, `Doctor Doom`, `Bahréin`) salgan **100% perfectos**.
3. **Agrupación y espaciado anti-choque:**
   - Mostrar **`2 a 4 palabras`** por grupo (unidades con sentido completo, máximo `22 caracteres` por línea, máximo `2 líneas`).
   - Renderizar cada grupo con `display: flex; flex-wrap: wrap; justify-content: center; align-items: center; column-gap: 18px; row-gap: 8px;` para que **jamás se peguen dos palabras**.
4. **Estilo limpio de alto contraste (sin empastar):**
   - Tamaño: **`54 – 60 px`**.
   - Color base: blanco puro (`#FFFFFF`).
   - Contorno limpio: `-webkit-text-stroke: 5px #080911; paint-order: stroke fill;` + sombra nítida tipo cartoon `filter: drop-shadow(0 5px 0 #080911) drop-shadow(0 8px 14px rgba(0,0,0,0.65));`.
   - **Palabra activa (karaoke suave):** cambia a amarillo cálido **`#FFE047`** (o **`#4ADE80`** en palabras clave) con un micro-impulso suave **`scale(1.07) translateY(-3px)`** (`0.14 s`, `back.out(2)`), volviendo a `scale(1.0)` cuando pasa a la siguiente palabra. **Prohibido** escalar a `1.22+` o dejar letras deformadas.
5. **Ubicación estricta en Safe Zone (`1080×1920`):**
   - Contenedor de subtítulos en `top: 1110px; height: 170px; left: 64px; right: 130px;` (termina en `y = 1280 px`, completamente libre de la descripción, usuario y barra de TikTok, y libre de los botones derechos).

---

## 6. Arquitectura Técnica en HyperFrames + GSAP + Audio FFmpeg

1. **Timeline determinista GSAP:**
   - Incluir `<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>` (reescrito localmente por el compilador de HyperFrames).
   - Construir `const tl = gsap.timeline({ paused: true });`, animar cámara, personajes, cortes de planos y subtítulos sobre `tl`, y registrar **`window.__timelines["main"] = tl; tl.seek(0);`**.
   - Prohibido `requestAnimationFrame`, `setInterval`, `Math.random()` sin semilla o `repeat: -1`.
2. **Diseño sonoro (FFmpeg):**
   - Voz principal clara al frente + cama musical rítmica suave (`-19 dB` bajo la voz) + SFX sincronizados con las acciones visibles (*whoosh* en barridos de cámara, *pop* en apariciones cartoon, *thud/boom* en cortes de impacto) + masterización final `loudnorm=I=-14:TP=-1.5:LRA=11`.
3. **Verificación visual obligatoria antes de entregar:**
   - Ejecutar `hyperframes lint` (`0` errores) y `hyperframes snapshot` en al menos **6 instantes distintos** (incluyendo cambios de plano y subtítulos largos) e inspeccionar la hoja de contacto (`contact-sheet.jpg`) verificando:
     - ¿Hay personajes 2D y escenarios completos en cada cuadro?
     - ¿Se ven espacios limpios entre todas las palabras del subtítulo?
     - ¿Cambia el encuadre/cámara cada `1.8 – 3.0 s`?
