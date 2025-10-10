# uncompyle6 version 3.9.1
# Python bytecode version base 3.7.0 (3394)
# Decompiled from: Python 3.12.2 (main, Feb  6 2024, 20:19:44) [Clang 15.0.0 (clang-1500.1.0.2.5)]
# Embedded file name: output/Live/mac_universal_64_static/Release/python-bundle/MIDI Remote Scripts/MiniLab_3/display.py
# Compiled at: 2024-03-09 01:30:22
# Size of source mod 2**32: 4592 bytes
from __future__ import absolute_import, print_function, unicode_literals
try:
    from ableton.v3.base import MultiSlot, depends, listens, task
    from ableton.v3.control_surface import Component
    from ableton.v3.control_surface.controls import ButtonControl
    from ableton.v3.live import display_name
except ImportError:
    from .local_ableton.v3.base import MultiSlot, depends, listens, task
    from .local_ableton.v3.control_surface import Component
    from .local_ableton.v3.control_surface.controls import ButtonControl
    from .local_ableton.v3.live import display_name

from .display_util import make_full_screen_message
from .logger_config import get_logger
NOTIFICATION_DURATION = 1

class DisplayComponent(Component):
    shift_button = ButtonControl()

    @depends(target_track=None, session_ring=None, send_midi=None)
    def __init__(self, identification, transport, target_track=None, session_ring=None, send_midi=None, *a, **k):
        self.logger = get_logger('DisplayComponent')
        self.logger.info("Initializing DisplayComponent...")

        try:
            self.logger.debug(a)
            self.logger.debug(k)
            (super().__init__)(name="Display", *a, **k)
            self.logger.debug("Super DisplayComponent initialized")

            self._send_midi = send_midi
            self._last_sent_message = None
            self.logger.debug("MIDI send function and message cache set")

            self.logger.debug("Setting up identification listener...")
            self._DisplayComponent__on_is_identified_changed.subject = identification
            self.logger.debug("Setting up transport event listener...")
            self._DisplayComponent__on_transport_event.subject = transport

            self._target_track = target_track
            self.logger.debug("Setting up target track listeners...")
            for arg in ('name', 'arm', 'implicit_arm', 'input_routing_type'):
                self.register_slot(MultiSlot(subject=target_track,
                  listener=(self._show_static_display),
                  event_name_list=(
                 "target_track", arg)))
            self.logger.debug("Target track listeners registered")

            self._session_ring = session_ring
            self.logger.debug("Setting up session ring listeners...")
            self._DisplayComponent__on_offset_changed.subject = session_ring
            self._DisplayComponent__on_scene_name_changed.subject = session_ring.scenes[0]

            self.logger.debug("Setting up song property listeners...")
            self.register_slot(self.song, self._on_global_property_changed, "is_playing")
            self.register_slot(self.song, self._on_global_property_changed, "record_mode")
            self.register_slot(self.song, self._on_global_property_changed, "session_record")

            self.logger.debug("Setting up tasks...")
            self._hide_notification_task = self._tasks.add(task.sequence(task.wait(NOTIFICATION_DURATION), task.run(self._show_static_display)))
            self._hide_notification_task.kill()
            self._show_static_display_task = self._tasks.add(task.run(self._do_show_static_display))
            self._show_static_display_task.kill()

            self.logger.info("DisplayComponent initialization complete")
        except Exception as e:
            self.logger.error(f"Error initializing DisplayComponent: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            raise

    @shift_button.released
    def shift_button(self, _):
        try:
            self.logger.debug("Shift button released")
            self._last_sent_message = None
            self._hide_notification_task.kill()
            self._do_show_static_display()
        except Exception as e:
            self.logger.error(f"Error handling shift button release: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")

    def _show_static_display(self):
        self._hide_notification_task.kill()
        self._show_static_display_task.restart()

    def _do_show_static_display(self):
        try:
            track = self._target_track.target_track
            scene_name = display_name(self._session_ring.scenes[0])
            self.logger.debug(f"Showing static display - Track: {track.name}, Scene: {scene_name}")
            self._send_message(make_full_screen_message(track.name, scene_name, track))
        except Exception as e:
            self.logger.error(f"Error showing static display: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")

    def _show_notification_display(self, line_1, line_2):
        track = self._target_track.target_track
        self.logger.info(f"Showing notification display - Line 1: {line_1 or track.name}, Line 2: {line_2}")
        self._send_message(make_full_screen_message((line_1 or track.name),
          line_2, track, display_pictograms=(not line_1)))
        self._hide_notification_task.restart()

    def _on_global_property_changed(self):
        if not self._hide_notification_task.is_running:
            self._show_static_display()

    @listens("offset")
    def __on_offset_changed(self, *_):
        self._DisplayComponent__on_scene_name_changed.subject = self._session_ring.scenes[0]
        self._DisplayComponent__on_scene_name_changed()

    @listens("name")
    def __on_scene_name_changed(self):
        self._show_static_display()

    @listens("is_identified")
    def __on_is_identified_changed(self, is_identified):
        if is_identified:
            live_version = self.application.get_major_version()
            self.logger.info(f"Controller identified with Live version {live_version}")
            self._show_notification_display("Live {}".format(live_version), "Connected")

    @listens("transport_event")
    def __on_transport_event(self, line_1, line_2):
        self._show_notification_display(line_1, line_2)

    def _send_message(self, message):
        try:
            if message != self._last_sent_message:
                self.logger.debug(f"Sending display message: {message}")
                self._send_midi(message)
            self._last_sent_message = message
        except Exception as e:
            self.logger.error(f"Error sending display message {message}: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
