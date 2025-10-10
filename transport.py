# uncompyle6 version 3.9.1
# Python bytecode version base 3.7.0 (3394)
# Decompiled from: Python 3.12.2 (main, Feb  6 2024, 20:19:44) [Clang 15.0.0 (clang-1500.1.0.2.5)]
# Embedded file name: output/Live/mac_universal_64_static/Release/python-bundle/MIDI Remote Scripts/MiniLab_3/transport.py
# Compiled at: 2024-03-11 15:53:16
# Size of source mod 2**32: 1664 bytes
from __future__ import absolute_import, print_function, unicode_literals
import Live

try:
    from ableton.v3.base import sign
    from ableton.v3.control_surface.components import TransportComponent as TransportComponentBase
    from ableton.v3.control_surface.controls import (
        ButtonControl,
        EncoderControl,
        ToggleButtonControl,
    )
    from ableton.v3.live import move_current_song_time
except ImportError:
    from .local_ableton.v3.base import sign
    from .local_ableton.v3.control_surface.components import (
        TransportComponent as TransportComponentBase,
    )
    from .local_ableton.v3.control_surface.controls import (
        ButtonControl,
        EncoderControl,
        ToggleButtonControl,
    )
    from .local_ableton.v3.live import move_current_song_time

from .logger_config import get_logger


class TransportComponent(TransportComponentBase):
    __events__ = ("transport_event",)
    arrangement_position_encoder = EncoderControl()
    tap_tempo_button = ButtonControl(
        color="Transport.TapTempo", pressed_color="Transport.TapTempoPressed"
    )
    loop_button = ToggleButtonControl(color="Transport.LoopOff", on_color="Transport.LoopOn")

    def __init__(self, *a, **k):
        self.logger = get_logger("TransportComponent")
        self.logger.info("Initializing TransportComponent...")

        try:
            super().__init__(*a, **k)
            self.logger.info("TransportComponent initialized successfully")
        except Exception as e:
            self.logger.error(f"Error initializing TransportComponent: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            raise

    @arrangement_position_encoder.value
    def arrangement_position_encoder(self, value, _):
        try:
            self.logger.debug(f"Arrangement position encoder value: {value}")
            move_current_song_time(self.song, sign(value))
            smpte_time = str(self.song.get_current_smpte_song_time(Live.Song.TimeFormat.smpte_25))
            self.logger.debug(f"Current SMPTE time: {smpte_time}")
            self.notify_transport_event("", smpte_time)
        except Exception as e:
            self.logger.error(f"Error handling arrangement position encoder: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")

    @tap_tempo_button.pressed
    def tap_tempo_button(self, _):
        try:
            self.logger.info("Tap tempo button pressed")
            if not self._end_undo_step_task.is_running:
                self.song.begin_undo_step()
            self._end_undo_step_task.restart()
            self.song.tap_tempo()
            tempo = int(self.song.tempo)
            self.logger.info(f"Tempo set to {tempo} BPM")
            self.notify_transport_event("Tap Tempo", "{} BPM".format(tempo))
        except Exception as e:
            self.logger.error(f"Error handling tap tempo button: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")

    @loop_button.released
    def loop_button(self, *_):
        try:
            loop_state = "ON" if self.song.loop else "OFF"
            self.logger.info(f"Loop button released - Loop mode: {loop_state}")
            self.notify_transport_event("Loop Mode", loop_state)
        except Exception as e:
            self.logger.error(f"Error handling loop button: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
