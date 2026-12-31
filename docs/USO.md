# MiniLab 3 custom: uso

Describe la versión **renovada** (rama `refresh`), instalada en la User Library. La sección 5 la compara con la original (`master`).

Fuentes: **[C]** código, **[S]** simulación con el framework de Live 12.4.17 y un Live falso, **[M]** manual de Arturia v1.0.5, **[H]** medido en el MiniLab.

En Settings > Link, Tempo & MIDI: superficie `MiniLab_3_custom`, entrada y salida `Minilab3 (MIDI)`. Los cambios del script se cargan al reiniciar Live.

## 1. Programa del teclado

- **Shift + pad 3** hasta que la pantalla diga **DAW** [M, p. 9 y 24]. Cicla entre ARTURIA, DAW y los User activados.
- El script reconoce solo el programa DAW [C]. En los demás, los controles de abajo no están garantizados.
- **Shift + pad 2, toque corto:** cambia entre los bancos A y B de pads [M].
- **Shift + pad 2, mantenido unos segundos:** entra en el banco Transport, un tercer banco del firmware 1.1 en adelante. Los pads 4-8 quedan como loop, stop, play, grabar y armar track, sin Shift, y los bancos A y B no se ven. Se sale repitiendo la pulsación larga. Sin comprobar en el hardware.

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
- Al seleccionar un track con instrumento, los encoders 1-8 parten **siempre en el instrumento**, aunque antes haya un efecto MIDI o hayas dejado elegido otro device [S]. Para llegar a los demás: Shift + girar.

## 4. Qué envían pads y teclas

| | Sale del teclado | Llega a Live [C, S] |
|---|---|---|
| Banco A | Notas 36-43, canal 10 [M] | 36-43, **canal 15**, siempre |
| Banco B | Notas 44-51, canal 10 [H] | 44-51, **canal 15**, siempre |
| Teclas | Canal elegido con Shift + tecla: Fa de la 1.ª octava = 1 ... Sol# de la 2.ª = 16 [M] | Sin cambios |

- **Por confirmar:** que cambiar el canal de las teclas no cambie el de encoders y faders. El script los espera en el canal 1; si dejan de responder, es esto.
- No usar el canal 10 para las teclas: el script lo toma como pads.

## 5. Original y renovada

| Original | Renovada |
|---|---|
| Error al activar el banco B (visto en logs de Live): los pads suenan, pero solo el primero queda configurado para iluminarse al tocarlo | Corregido, los 8 |
| Error al salir del programa DAW: el banco B no se libera bien | Corregido |
| Shift + encoder: el primer paso siempre sube o avanza, aunque gires a la izquierda (salvo en 0) | El primer paso solo sirve de referencia, salvo en los extremos |
| Escribe un log propio en su carpeta | Usa el log de Live |
| El banco B sigue al Drum Rack del track seleccionado | **Los 16 pads van siempre por el canal 15**, notas 36-51, sin importar el track |
| Pads del banco A sin luz fija | Banco A ámbar (1-4) y verde (5-8); banco B azul (1-4) y rojo (5-8) |
| Encoders 1-8: en el S-1 caen en el rack de los pads, que va antes del instrumento | Parten en el instrumento de cada track |

El resto del mapa de controles es el mismo.

## 6. Con el template `live_session`

**Pads → S-1**, siempre, sin importar el track seleccionado. El rack `Pads 4 progresiones` da una progresión a cada grupo de 4 pads:

| Pads | Color | Progresión | Raíces |
|---|---|---|---|
| A 1-4 | Ámbar | Lofi | Fa, Mi, Re, La |
| A 5-8 | Verde | Susurro | La, Mi, Fa, Sol |
| B 1-4 | Azul | Disco | Re, Sol, Do, La |
| B 5-8 | Rojo | Do menor | Do, Lab, Mib, Sib |

- Cada pad toca el acorde de séptima de su raíz en la escala del grupo.
- Macros `Escala A 1-4` ... `Escala B 5-8`: escala de cada grupo, en este orden: mayor (0), menor (21), dórico (42), mixolidio (64), lidio (85), frigio (106), locrio (127).
- Macros `Pad 1` a `Pad 4`, en el rack interno `Notas de los pads` de cada grupo: raíz de cada pad, de Do (0) a Si (127).
- El track S-1 queda armado: lanzar un slot vacío de su columna graba.

**Encoders 1-8**, al seleccionar cada track:

| Track | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Volca Bass | HW / Plugin | Cutoff | Resonance | Env Mod | Decay | Accent | Distorsion | Sub Osc |
| Model D | HW / Plugin | Cutoff | Resonance | Contour | Decay | Drive | Osc 3 | Movement |
| S-1 | HW / Plugin | Cutoff | Resonance | Env filtro | Attack | Decay | Release | LFO filtro |
| TR-6S | HW / Plugin | Drive | Vintage | | | | | |

En Volca Bass, Model D y S-1, el encoder 1 mezcla: 0 es solo hardware, 127 solo plugin. En TR-6S cambia de golpe a la mitad. Los encoders 4-8 solo afectan al plugin.

**Teclado → instrumento:** mantener Shift y tocar una tecla para elegir el canal. Sin comprobar en el equipo.

| Tecla | Canal | Instrumento | Armar el track |
|---|---|---|---|
| Fa, 1.ª octava | 1 | Volca Bass | Sí |
| Fa#, 1.ª octava | 2 | Model D | Sí |
| Sol, 2.ª octava | 15 | S-1 | Ya está armado |

El TR-6S no recibe el teclado: su track está sin entrada MIDI. En el canal 15, las teclas de las notas 36 a 51 también tocan los acordes de los pads.

Manual: [MiniLab 3 v1.0.5, copia del PDF de Arturia](https://m.media-amazon.com/images/I/91FMZCbZsDL.pdf). Un firmware más nuevo puede diferir.
