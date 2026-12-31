# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

MIDI Remote Script for the Arturia MiniLab 3 in Ableton Live 12. It started as Live's factory `MiniLab_3` script, decompiled, so most modules (`analog_lab`, `display`, `encoder`, `sysex`, `transport`...) mirror the factory behaviour. The custom parts are `control_encoders.py`, `session_encoder.py` and `mappings.py`.

## Running and debugging

There is no build, lint or test suite. The code only runs inside Ableton Live (Python 3.11), so a check means loading it there:

1. Copy this folder to `<User Library>/Remote Scripts/MiniLab_3_custom/`. Live shows the folder name as the control surface name, and imports are relative, so any valid module name works.
2. Restart Live. It imports scripts only at startup and does not list new folders until then.
3. Select it in Settings > Link, Tempo & MIDI with the `Minilab3 (MIDI)` ports as input and output.

```bash
grep -n "RemoteScriptError\|MiniLab_3_custom" ~/Library/Preferences/Ableton/Live\ */Log.txt | tail -50
```

Import errors and unhandled exceptions appear there as `RemoteScriptError`. `logging.getLogger(__name__)` at INFO or above goes to the same file, so no file handler is needed.

Syntax check outside Live:

```bash
python3.11 -m py_compile *.py
```

## The `ableton.v3` framework

The framework is internal to Live, undocumented, and shipped as `.pyc` in `Ableton Live 12 *.app/Contents/App-Resources/MIDI Remote Scripts/ableton/`. It changes between minor versions of Live.

- `local_ableton/` (git-ignored, may be missing) is a decompiled copy from an older Live 12. Use it to learn the structure, never to confirm a signature: check the `.pyc` of the installed version with `dis` under Python 3.11. For example, `PlayableControl.Mode` was an enum there and is a Boost `State` without `.name` in 12.4.
- Overriding private framework methods is unavoidable here. Prefer an override that does not depend on private helpers of the base class.
- A mode in `mappings.py` gives an element to a component by calling `set_<name>` if it exists, else `<name>.set_control_element`. It passes `None` when the mode ends.
- An exception in a `set_<name>` method is caught and logged as "Error when trying to give control". The script keeps running with that control half configured.

## Architecture

`Specification` in `__init__.py` ties together elements, skin, component map and mappings. `elements.py` declares the hardware, `mappings.py` decides what each control does in each mode, and components hold the behaviour.

- **Main modes** follow the program of the keyboard. The hardware sends a sysex on program change, and `SysexElement` turns it into `user` (index 0, Arturia programs: pads only translated to a channel) or `main` (index 1, DAW program). Nothing in `main` works in another program.
- **Encoders exist twice.** Encoders 1-8 are one matrix (`Encoders`, device parameters) plus 8 individual elements on the same CCs (`Tempo_Encoder`...), used while Shift is held. The individual ones exist to avoid the parameter feedback of `RealigningEncoderElement`.
- **Encoders are absolute (0-127).** `ControlEncodersComponent` derives a direction from consecutive values. They move while Shift is up, so `mappings.py` clears the last values on every Shift press; the first tick is only a reference, except at 0 and 127.
- **Encoders start on the instrument.** `DeviceProvider` selects the first instrument of a newly selected track, because the S-1 track has a MIDI effect rack before it.
- **Pads never depend on the selected track.** In both modes they are only translated to `PAD_TRANSLATION_CHANNEL` (channel 15 in Live's choosers), so a track with that MIDI From channel always gets them. In the owner's template that track is the S-1, with a rack that turns the 16 pads into chords (`pad_progressions.py` in the template generator); the pad colors in `light_chord_pads` match it.
- **The display encoder is relative** and sends other CCs while Shift is held (`Shifted_Display_Encoder*`), so its shifted functions need no Shift logic.
- **Display and pad colours are sysex**, built in `display_util.py` and `midi.py`. `DisplayComponent` skips repeated messages.

## Control map (DAW program)

| Control | Function |
|---|---|
| Encoders 1-8 | Parameters of the selected device |
| Shift + encoders 1-8 | Tempo, cue volume, clip groove, global groove, track, loop start, loop end, scene |
| Faders 1-4 | Volume, send A, send B, pan of the selected track |
| Display encoder, Session view | Turn: track. Press: solo |
| Shift + display encoder, Session view | Turn: device. Press: device on/off |
| Display encoder, Arrangement view | Turn: song position. Press: play |
| Pads, both banks | Notes 36-51 on channel 15 |
| Shift + pads | Loop, stop, play, record; the tap tempo pad arms the track |

`docs/USO.md` is the usage guide for the owner, in Spanish.

Not mapped, unlike the factory script: clip launch on pad bank A, drum rack pads on bank B, scene launch on the display encoder, tap tempo.
