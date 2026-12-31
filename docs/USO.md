# MiniLab 3 custom: uso

Describe la versión **original** (`master`). La **renovada** (rama `refresh`), copiada a la User Library el 30-12, se usa igual, salvo lo indicado en las secciones 5 y 6.

Fuentes: **[C]** código, **[S]** simulación con el framework de Live 12.4.17 y un Live falso, **[M]** manual de Arturia v1.0.5. Nada está probado en el hardware.

> **Antes de usarlo:** según el log de Live 12.4.17 (30-12, 15:41), la superficie elegida era `MiniLab_3`, la de fábrica. Reiniciar Live y elegir `MiniLab_3_custom` en Settings > Link, Tempo & MIDI, con entrada y salida `Minilab3 (MIDI)`.

## 1. Programa del teclado

- **Shift + pad 3** hasta que la pantalla diga **DAW** [M, p. 9 y 24]. Cicla entre ARTURIA, DAW y los User activados.
- El script reconoce solo el programa DAW [C]. En los demás, los controles de abajo no están garantizados.
- **Shift + pad 2** cambia entre los bancos A y B de pads [M, p. 7].

## 2. Controles (programa DAW)

| Control | Session | Arrangement |
|---|---|---|
| Girar encoder de pantalla | Track anterior o siguiente | Mover la posición de la canción |
| Presionar encoder de pantalla | Solo del track | Play / stop |
| Shift + girar | **Device anterior o siguiente** | Nada |
| Shift + presionar | Device on / off | Nada |
| Shift + pad 7 | Grabar en Session | Grabar en Arrangement |

Igual en las dos vistas:

| Control | Sin Shift | Con Shift |
|---|---|---|
| Encoder 1 | Parámetro 1 del device | Tempo, ±1 BPM |
| Encoder 2 | Parámetro 2 | Volumen de cue |
| Encoder 3 | Parámetro 3 | Groove del clip seleccionado |
| Encoder 4 | Parámetro 4 | Groove global, 0-130 % |
| Encoder 5 | Parámetro 5 | Track anterior o siguiente |
| Encoder 6 | Parámetro 6 | Inicio del loop del clip, 1/64 por paso |
| Encoder 7 | Parámetro 7 | Fin del loop del clip, 1/64 por paso |
| Encoder 8 | Parámetro 8 | Escena anterior o siguiente |
| Faders 1-4 | Volumen, send A, send B, pan del track seleccionado | Sin función |
| Pads 1-3 | Notas | Arpegiador, banco A/B, programa (los maneja el teclado [M]) |
| Pads 4, 5, 6 | Notas | Loop, stop, play |
| Pad 8 | Notas | **Armar el track** (el manual dice tap tempo; el script lo cambia) |

## 3. Moverse entre tracks y devices

Lo que recordabas es correcto, pero **solo en Session**:

- **Tracks:** girar el encoder de pantalla. Recorre todos los tracks, los returns y el Main.
- **Devices:** Shift + girar. Recorre los devices del track, sin entrar en los racks. Los encoders 1-8 pasan a controlar el device elegido.
- En Arrangement solo queda Shift + encoder 5 para cambiar de track (tracks visibles, sin returns ni Main). No hay control para cambiar de device.
- El script no permite fijar los controles a un track: siempre siguen al seleccionado.

## 4. Qué envían pads y teclas (versión original)

| | Sale del teclado [M] | Llega a Live [C, S] |
|---|---|---|
| Banco A | Notas 36-43, canal 10 | **36-43, canal 15**, siempre |
| Banco B, con Drum Rack en el track seleccionado | Notas 44-51, canal 10 | Notas de los pads visibles del rack, **canal 16** |
| Banco B, sin Drum Rack | Igual | 44-51, canal 10, si aún no se pasó por un Drum Rack. Si se pasó, conserva la última traducción (canal 16) |
| Teclas | Canal elegido con Shift + tecla: Fa de la 1.ª octava = 1 ... Sol# de la 2.ª = 16 | Sin cambios: el script no las toca |

- Las notas de pads y teclas **pasan al track**. El script solo consume los controles de la sección 2, incluidos Shift + pads 4-8.
- Para mandar pads siempre al mismo track, sirve el **banco A**: sus notas y canal no dependen del track seleccionado. En ese track: MIDI From `Minilab3 (MIDI)`, canal 15, monitor In.
- **Por confirmar:** que el filtro de canal del track vea el canal ya traducido (15) y no el original (10).
- **Por confirmar:** que cambiar el canal de las teclas no cambie el de encoders y faders. El script los espera en el canal 1; si dejan de responder, es esto.
- No usar los canales 10, 15 ni 16 para las teclas.

## 5. Original y renovada

| Original | Renovada |
|---|---|
| Error al activar el banco B (visto en logs de Live): los pads suenan, pero solo el primero queda configurado para iluminarse al tocarlo | Corregido, los 8 |
| Error al salir del programa DAW: el banco B no se libera bien | Corregido |
| Shift + encoder: el primer paso siempre sube o avanza, aunque gires a la izquierda (salvo en 0) | El primer paso solo sirve de referencia, salvo en los extremos |
| Escribe un log propio en su carpeta | Usa el log de Live |
| El banco B sigue al Drum Rack del track seleccionado | **Los 16 pads van siempre por el canal 15**, notas 36-51, sin importar el track |
| Pads del banco A sin luz fija | Un color por canción: ámbar (1-4), azul (5-8), verde (9-12); 13-16 apagados |

El resto del mapa de controles es el mismo.

## 6. Pads como progresión y teclado por canal (renovada)

Necesita los tracks de ruteo del template. Sin probar en Live.

- **Pads → S-1:** el rack `Progresiones MiniLab` (Presets > MIDI Effects > MIDI Effect Rack) convierte cada pad en un acorde.

| Pads | Canción | Acordes |
|---|---|---|
| Banco A, 1-4 | 1 Lofi | Fmaj7, Em7, Dm7, Am7 |
| Banco A, 5-8 | 2 Susurro | Am9, Em7, Fmaj9, G6 |
| Banco B, 1-4 | 3 Disco | Dm9, G9, Cmaj9, Am9 |

- **Teclado → instrumento:** el canal es el número de columna. Mantener Shift y tocar una tecla de la primera octava:

| Tecla | Canal | Instrumento |
|---|---|---|
| Fa | 1 | Volca Bass |
| Fa# | 2 | Model D |
| Sol | 3 | S-1 |
| Sol# | 4 | TR-6S |

- No hace falta armar el track para tocarlo. Si además está armado, las notas suenan dobles.

Manual: [MiniLab 3 v1.0.5, copia del PDF de Arturia](https://m.media-amazon.com/images/I/91FMZCbZsDL.pdf). Un firmware más nuevo puede diferir.
