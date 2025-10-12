# uncompyle6 version 3.9.1
# Python bytecode version base 3.7.0 (3394)
# Decompiled from: Python 3.12.2 (main, Feb  6 2024, 20:19:44) [Clang 15.0.0 (clang-1500.1.0.2.5)]
# Embedded file name: output/Live/mac_universal_64_static/Release/python-bundle/MIDI Remote Scripts/MiniLab_3/session_encoder.py
# Compiled at: 2024-03-11 15:53:16
# Size of source mod 2**32: 3000 bytes

from __future__ import absolute_import, print_function, unicode_literals

from .logger_config import get_logger

logger = get_logger('SessionEncoder')

try:
    from ableton.v3.control_surface import Component
    from ableton.v3.control_surface.controls import ButtonControl, StepEncoderControl, MappedControl
    from ableton.v3.control_surface.display import Renderable
    from ableton.v3.base import clamp
except ImportError:
    from .local_ableton.v3.control_surface import Component
    from .local_ableton.v3.control_surface.controls import ButtonControl, StepEncoderControl, MappedControl
    from .local_ableton.v3.control_surface.display import Renderable
    from .local_ableton.v3.base import clamp


class SessionEncoderComponent(Component, Renderable):
    """
    Simple session encoder component that handles:
    - Normal roll: Change track selection
    - Press: Solo current track
    - Shift roll: Change device within instrument
    - Shift press: Enable/disable device
    """

    # Controls
    encoder = StepEncoderControl(num_steps=64)
    shifted_encoder = StepEncoderControl(num_steps=64)
    button = ButtonControl()
    shift_button = ButtonControl()

    def __init__(self, name='Session_Encoder', *a, **k):
        super().__init__(*a, name=name, **k)
        self.logger = get_logger('SessionEncoder')

    def set_encoder(self, encoder):
        """Set the encoder control element"""
        self.encoder.set_control_element(encoder)

    def set_shifted_encoder(self, encoder):
        """Set the shifted encoder control element"""
        self.shifted_encoder.set_control_element(encoder)
        self.logger.debug("Shifted encoder control element set for SessionEncoder")

    def set_button(self, button):
        """Set the button control element"""
        self.button.set_control_element(button)
        self.logger.debug("Button control element set for SessionEncoder")

    def set_shift_button(self, button):
        """Set the shift button for detecting shift state"""
        self.shift_button.set_control_element(button)
        self.logger.debug("Shift button set for SessionEncoder")

    @encoder.value
    def encoder(self, value, _):
        """Handle normal encoder rotation (track navigation)"""
        self.logger.debug(f"SessionEncoder received normal encoder input: {value}")

        if not self.is_enabled():
            self.logger.warning("SessionEncoder is not enabled")
            return

        try:
            # Normal roll: Navigate tracks
            self._navigate_track(value > 0)
        except Exception as e:
            self.logger.error(f"Error handling normal encoder rotation: {e}")

    @shifted_encoder.value
    def shifted_encoder(self, value, _):
        """Handle shifted encoder rotation (device navigation)"""

        if not self.is_enabled():
            self.logger.warning("SessionEncoder is not enabled")
            return

        try:
            self._navigate_device(value > 0)
        except Exception as e:
            self.logger.error(f"Error handling shifted encoder rotation: {e}")

    def _navigate_track(self, forward):
        """Navigate to next/previous track including returns and master"""
        try:
            current_track = self.song.view.selected_track

            # Get all tracks including returns and master
            all_tracks = list(self.song.tracks) + list(self.song.return_tracks) + [self.song.master_track]

            if not all_tracks:
                return

            current_index = all_tracks.index(current_track) if current_track in all_tracks else 0
            new_index = clamp((current_index + (1 if forward else -1)), 0, len(all_tracks) - 1)

            self.song.view.selected_track = all_tracks[new_index]
            self.logger.debug(f"Navigated to track: {all_tracks[new_index].name}")

        except Exception as e:
            self.logger.error(f"Error navigating track: {e}")

    def _navigate_device(self, forward):
        """Navigate to next/previous device (move blue hand)"""
        try:
            current_track = self.song.view.selected_track
            if not current_track or not current_track.devices:
                return

            devices = list(current_track.devices)
            if not devices:
                return

            # Find current device index
            current_index = 0
            for i, device in enumerate(devices):
                if device == current_track.view.selected_device:
                    current_index = i
                    break

            # Navigate to next/previous device
            new_index = clamp((current_index + (1 if forward else -1)), 0, len(devices) - 1)
            new_device = devices[new_index]

            # Select the new device (this moves the blue hand)
            self.song.view.select_device(new_device, False)

        except Exception as e:
            self.logger.error(f"Error navigating device: {e}")

    @button.pressed
    def button(self, _):
        """Handle button press"""
        if not self.is_enabled():
            return

        try:
            self._toggle_track_solo()
        except Exception as e:
            self.logger.error(f"Error handling button press: {e}")

    @shift_button.pressed
    def shift_button(self, _):
        """Handle shift button press"""
        try:
            self._toggle_device_on_off()
        except Exception as e:
            self.logger.error(f"Error handling shift button press: {e}")

    def _toggle_track_solo(self):
        """Toggle solo on the current track"""
        try:
            current_track = self.song.view.selected_track
            if current_track and current_track != self.song.master_track:
                current_track.solo = not current_track.solo
                self.logger.debug(f"Toggled solo on track: {current_track.name} -> {current_track.solo}")
        except Exception as e:
            self.logger.error(f"Error toggling track solo: {e}")

    def _toggle_device_on_off(self):
        """Toggle the currently selected device on/off"""
        try:
            current_track = self.song.view.selected_track
            if current_track and current_track.devices:
                # Get the currently selected device
                selected_device = current_track.view.selected_device
                if selected_device and hasattr(selected_device, 'parameters'):
                    # Look for device on/off parameter
                    for param in selected_device.parameters:
                        if param.original_name.startswith("Device On"):
                            param.value = 1.0 if param.value == 0.0 else 0.0
                            return
                self.logger.warning("No toggleable device found or no device selected")
        except Exception as e:
            self.logger.error(f"Error toggling device on/off: {e}")

    def update(self):
        """Update the component"""
        super().update()
        if self.is_enabled():
            self.logger.info("=== SESSION_ENCODER MODE ACTIVATED ===")
            self.logger.debug("SessionEncoderComponent updated")

    def disconnect(self):
        """Clean up when disconnecting"""
        super().disconnect()
        self.logger.info("SessionEncoderComponent disconnected")
