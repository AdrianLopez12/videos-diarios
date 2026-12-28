# Reglas Obligatorias para Videos Animados Virales (TikTok / Reels / Shorts)

> **Propósito:** Este documento es el estándar obligatorio para producir cualquier video en `videos-diarios` usando **Edge TTS + FFmpeg + Whisper + HyperFrames (GSAP)**. Ningún video puede exportarse ni subirse a Google Drive o GitHub Pages si no cumple estas reglas.

---

## 1. Diagnóstico: ¿por qué falló el video anterior?

El prototipo anterior (`segunda_guerra_mundial_hyperframes.mp4`, 100.8 s) **NO cumple** con el estándar viral de TikTok por 7 errores concretos que quedan **estrictamente prohibidos**:

1. **Efecto PowerPoint:** imágenes estáticas durando `15–18 s` cada una con un zoom lentísimo.
2. **Encabezado gigante fijo:** un título bloqueando el `25%` superior de la pantalla todo el video.
3. **Subtítulos en zona muerta:** colocados en `bottom: 170px` (y barra en `bottom: 92px`), donde la interfaz de TikTok (usuario, descripción, audio y barra de progreso) los tapa.
4. **Subtítulos planos sin impacto:** caja gris translúcida aburrida con frases largas sin animación *pop*.
5. **Cero narrativa animada:** sin mapas vectoriales en movimiento, sin flechas militares, sin cifras gigantes animadas, sin *camera punch* ni *shake*.
6. **Ritmo lento y voz monótona:** 100.8 s totales, pausas largas al inicio/final de cada escena y voz a `+0%` sin SFX.
7. **Barra de progreso engañosa:** todos los nodos de la línea de tiempo se mostraban iluminados desde el segundo 0.
8. **Imágenes estáticas generadas:** **ESTRICTAMENTE PROHIBIDO** usar imágenes estáticas generadas por IA (JPG/PNG de fondo tipo pintura o fotografía). Todo elemento visual debe ser **animación real en código** (SVG vectoriales animados, geometría CSS/HTML, tipografía cinética, gráficos, partículas, transiciones y escenas construidas en **HyperFrames + GSAP**).

---

## 2. Formato y Zona Segura de TikTok (`1080×1920`)

Siempre diseñar **nativamente en `9:16` (`1080×1920`)** — nunca recortar un video horizontal.

```text
+-----------------------------------+  y = 0 px
|   ZONA MUERTA SUPERIOR (UI app)   |  y = 0 – 170 px (Pestañas Para Ti / Siguiendo)
+-----------------------------------+  y = 170 px
|  Títulos de impacto / cifras /    |  y = 180 – 520 px (solo 1–2.5 s, nunca fijos)
|  badges cortos de escena          |
|                                   |
|  ÁREA PROTAGONISTA DE ANIMACIÓN   |  y = 400 – 1060 px  [x = 60 – 940 px]
|  (Mapas SVG, flechas, personajes, |                      (Derecha 140 px libre
|   objetos, escenas, gráficos)     |                       por botones TikTok)
|                                   |
|  SUBTÍTULOS KINÉTICOS (Whisper)   |  y = 1080 – 1320 px (1–3 palabras max)
+-----------------------------------+  y = 1330 px
|   ZONA MUERTA INFERIOR (UI app)   |  y = 1330 – 1920 px
|   (usuario, caption, música,      |  ⚠️ PROHIBIDO poner texto,
|    barra de progreso de TikTok)   |     subtítulos o timelines aquí
+-----------------------------------+  y = 1920 px
```

- **Resolución:** `1080×1920`, `30 fps` (o `60 fps` para motion graphics muy rápidos), H.264 `yuv420p`, `+faststart`.
- **Margen derecho:** mínimo **`140 px` libres** (`x <= 940 px`) para no chocar con Like, Comentarios, Guardar y Compartir.
- **Margen inferior:** **nada legible por debajo de `y = 1330 px`**.
- **Prohibido:** headers fijos permanentes o líneas de tiempo decorativas en el borde inferior.

---

## 3. Reglas de Guion y Retención

Referencias de métricas objetivo en TikTok (2026):
- **Retención al segundo 3:** `>= 70%`
- **Retención al segundo 15:** `>= 60%`
- **Retención al segundo 30:** `>= 50%`
- **Duración ideal:** **`35–58 segundos`** (máximo absoluto `70 s` solo si es una serie altamente dinámica). Si el tema es largo, dividirlo en **Parte 1, Parte 2, Parte 3**.

### Estructura obligatoria
1. **Hook (`0.0 – 2.5 s`) — *Mid-Motion*:**
   - **Prohibido:** saludos, títulos introductorios lentos o preguntas genéricas (*"¿Cómo empezó la guerra...?"*).
   - **Obligatorio:** arrancar con una afirmación brutal, un dato extremo o una contradicción visual/verbal.
   - *Ejemplo bueno:* `"En solo 6 semanas, el ejército más temido de Europa cayó… y este mapa explica el error fatal."`
   - *Ejemplo malo:* `"En septiembre de 1939 comenzó la Segunda Guerra Mundial..."`
2. **Escalado con micro-ganchos (cada `8–10 s`):**
   - Cada bloque debe abrir una pregunta o tensión nueva (*"Pero cometieron un segundo error…"*, *"Y justo aquí todo cambió…"*, *"Lo que nadie cuenta de este día es…"*).
3. **Remate / Loop final (`últimos 2–3 s`):**
   - Cerrar con una frase memorable que conecte con la primera frase para incentivar la repetición (*rewatch*) o un CTA corto a la siguiente parte.
4. **Economía verbal:** frases cortas (`6–12 palabras`), lenguaje directo y coloquial, **sin relleno académico**.

---

## 4. Reglas de Ritmo Visual y Cortes

- **Cambio visual obligatorio cada `1.5 – 3.5 segundos`** (*pattern interrupt*):
  - Cambio de ángulo/encuadre, entrada de mapa o flecha, cifra gigante, recorte/sticker, *zoom punch* o nueva escena.
- **Límite máximo de una imagen sin cambio visual:** **`3.5 segundos`**.
- **Prohibido:** mantener un fondo fijo `10–18 s` aunque tenga zoom suave.
- **Transiciones rápidas:** `0.15 – 0.30 s` con *easing* agresivo (`power3.out`, `expo.out`, *whip-pan*, *flash cut*, *iris/mask wipe*). Prohibido *crossfade* lento de `0.8 s`.

---

## 5. Reglas de Animación en HyperFrames + GSAP

HyperFrames existe para **motion graphics reales en HTML/CSS/SVG/GSAP**, no para simular un pase de diapositivas.

### Obligatorio en cada video
1. **Timeline real con GSAP (`window.__timelines`):**
   - Usar GSAP (`back.out(1.7)`, `power4.out`, `elastic.out`, *stagger*) en lugar de `linear` o fades planos.
2. **Al menos 3 tipos de elementos animados reales por video:**
   - **Mapas vectoriales SVG** con fronteras iluminándose y rutas/flechas animadas (`stroke-dashoffset`).
   - **Tipografía cinética / cifras gigantes** (ej. `"1939"`, `"150,000 SOLDADOS"`, `"-30°C"`) entrando con *scale bounce* o *count-up*.
   - **Movimiento de cámara virtual:** *zoom punch* (`scale 1.0 → 1.18` en `0.25 s`), *pan* hacia la zona del mapa que se narra y *micro camera shake* en explosiones/fechas clave.
   - **Capas visuales con profundidad (parallax):** fondo + ilustración/mapa + gráficos SVG/etiquetas + partículas sutiles + vignette.
3. **Sub-composiciones limpias:** dividir escenas en módulos para que `hyperframes lint` tenga `0 errores` y cada escena sea editable por separado.
4. **Cohesión visual:** paleta definida de 3 colores (fondo oscuro contrastado + color primario cálido/neutro + **1 color de acento fuerte** para lo que debe llamar la atención en cada segundo).

---

## 6. Reglas de Subtítulos Virales (Whisper)

Los subtítulos deben generarse con **Whisper (`faster-whisper`)** sobre la pista de voz **ya recortada y acelerada**.

- **Cantidad por pantalla:** **`1 a 3 palabras` por golpe** (máximo `16–20 caracteres`). Prohibido párrafos o dos líneas largas.
- **Posición exacta:** centrado horizontalmente en `y = 1120 px` (siempre dentro de `1080 – 1320 px`).
- **Estilo visual:**
  - Fuente **Sans Extra-Bold / Black** en mayúsculas o tipo título, tamaño **`68 – 84 px`**.
  - **Sin caja gris opaca.** Usar contorno negro grueso (`text-stroke` / `paint-order: stroke fill`) + sombra dura (`0 6px 18px rgba(0,0,0,0.85)`).
  - **Palabra activa:** cambio instantáneo a color acento (`#FFE047` amarillo viral o `#FF453A` rojo en palabras de peligro/conflicto) + animación **`scale(1.0 → 1.18 → 1.04)`** con *bounce*.
- **Énfasis selectivo:** palabras clave (números, países, verbos de acción) pueden subir a tamaño `96 px` o color rojo/dorado.

---

## 7. Reglas de Voz (Edge TTS) y Diseño Sonoro (FFmpeg)

- **Voz enérgica:** Edge TTS en español (`es-EC-LuisNeural`, `es-MX-JorgeNeural` o `es-CO-GonzaloNeural`) con velocidad **`+10%` a `+16%`** (nunca `+0%` si suena lenta).
- **Cero silencios muertos (FFmpeg):**
  - Aplicar recorte automático de pausas largas (`silenceremove`) para que **ninguna pausa supere `0.25 s`**.
- **Efectos de sonido (SFX) obligatorios:**
  - *Whoosh* en cada cambio de escena / aparición de mapa (`-10 dB`).
  - *Boom / low hit* en fechas clave, explosiones o datos impactantes (`-8 dB`).
  - *Riser* sutil antes del clímax o punto de giro.
  - *Pop / click* ligero en cifras animadas o aparición de etiquetas.
- **Música de fondo con *ducking*:**
  - Volumen **`-18 dB` a `-22 dB`** bajo la voz (`sidechaincompress` o `volume=0.18`).
- **Loudness final:** normalizar con FFmpeg `loudnorm=I=-14:TP=-1.5:LRA=11` para sonar fuerte y claro en celular.

---

## 8. Flujo Técnico con los 4 Motores

```text
1. GUION VIRAL (Hook <2.5s + bloques de 2–3s + loop)
        ↓
2. EDGE TTS (voz neural rápida +12% a +16%)
        ↓
3. FFMPEG (recorte de silencios >0.25s + normalización)
        ↓
4. WHISPER (faster-whisper → tiempos exactos por palabra + .srt)
        ↓
5. HYPERFRAMES + GSAP (1080×1920, safe zone, mapas/flechas SVG,
   zoom punches, cifras count-up, subtítulos 1–3 palabras pop)
        ↓
6. FFMPEG (mezcla voz + música ducked + SFX + -14 LUFS + +faststart)
```

---

## 9. Checklist de Aprobación (Puerta de Calidad)

Antes de subir un video a Drive o GitHub Pages, **todos** los puntos deben ser **SÍ**:

- [ ] ¿El primer segundo (`0.0 – 1.5 s`) arranca en movimiento con un hook impactante?
- [ ] ¿Hay un cambio visual nuevo cada **`1.5 – 3.5 s`**? (cero diapositivas quietas).
- [ ] ¿La duración está en **`35 – 58 s`** (o justificada <70 s)?
- [ ] ¿Todo texto y subtítulo está dentro de la **Safe Zone (`y = 170 – 1330 px`, `x <= 940 px`)**?
- [ ] ¿Los subtítulos muestran **`1 – 3 palabras`**, sin caja gris, con *pop* y color acento?
- [ ] ¿Hay **animación real** (mapas/flechas SVG, cifras gigantes, *zoom punch*, *shake*) y no solo Ken Burns?
- [ ] ¿Se eliminaron silencios `>0.25 s` y la voz tiene energía (`+10%` a `+16%`)?
- [ ] ¿Incluye música con *ducking* + SFX (*whoosh/boom*) y volumen normalizado a `-14 LUFS`?
- [ ] ¿`hyperframes lint` pasó con **`0` errores** y se inspeccionaron al menos **3 capturas** (inicio, mitad y final)?
