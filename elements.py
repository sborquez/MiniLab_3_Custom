# uncompyle6 version 3.9.1
# Python bytecode version base 3.7.0 (3394)
# Decompiled from: Python 3.12.2 (main, Feb  6 2024, 20:19:44) [Clang 15.0.0 (clang-1500.1.0.2.5)]
# Embedded file name: output/Live/mac_universal_64_static/Release/python-bundle/MIDI Remote Scripts/MiniLab_3/elements.py
# Compiled at: 2024-03-09 01:30:22
# Size of source mod 2**32: 2398 bytes
from __future__ import absolute_import, print_function, unicode_literals
try:
    from ableton.v3.control_surface import MIDI_NOTE_TYPE, ElementsBase, MapMode, create_sysex_sending_button
    from ableton.v3.control_surface.elements import ButtonMatrixElement
except ImportError:
    from .local_ableton.v3.control_surface import MIDI_NOTE_TYPE, ElementsBase, MapMode, create_sysex_sending_button
    from .local_ableton.v3.control_surface.elements import ButtonMatrixElement

from .encoder import EncoderElement, RealigningEncoderElement
from .midi import LED_HEADER, PAD_ID_TO_SYSEX_ID, SYSEX_HEADER
from .sysex import SysexElement
from .logger_config import get_logger
NUM_TRACKS = 8
NUM_SCENES = 1

def create_rgb_pad(identifier, name, **k):
    logger = get_logger('Elements')

    try:
        return create_sysex_sending_button(
     identifier, name, LED_HEADER + (PAD_ID_TO_SYSEX_ID[identifier],), is_rgb=True, **k)
    except Exception as e:
        logger.error(f"Error creating RGB pad {name} (ID: {identifier}): {e}")
        logger.error(f"Exception type: {type(e).__name__}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise


class Elements(ElementsBase):

    def __init__(self, *a, **k):
        self.logger = get_logger('Elements')
        self.logger.info("Initializing Elements...")

        try:
            (super().__init__)(*a, **k)

            self.add_button(27, "Shift_Button")

            self.add_encoder(28, "Display_Encoder", map_mode=(MapMode.LinearBinaryOffset))
            self.add_encoder(29,
              "Shifted_Display_Encoder", map_mode=(MapMode.LinearBinaryOffset))

            self.add_button(118, "Display_Encoder_Button")
            self.add_button(119, "Shifted_Display_Encoder_Button")

            self.add_matrix([
             [
              86, 87, 89, 90, 110, 111, 116, 117]],
              "Encoders",
              element_factory=RealigningEncoderElement)

            self.add_element("Volume_Fader", EncoderElement, 14)
            self.add_element("Send_A_Fader", EncoderElement, 15)
            self.add_element("Send_B_Fader", EncoderElement, 30)
            self.add_element("Pan_Fader", EncoderElement, 31)


            # Custom encoders - simple encoders for logging
            self.add_encoder(86, "Tempo_Encoder", map_mode=(MapMode.Absolute))
            self.add_encoder(87, "Cue_Volume_Encoder", map_mode=(MapMode.Absolute))
            self.add_encoder(89, "Clip_Groove_Selection_Encoder", map_mode=(MapMode.Absolute))
            self.add_encoder(90, "Global_Groove_Encoder", map_mode=(MapMode.Absolute))
            self.add_encoder(110, "Track_Selection_Encoder", map_mode=(MapMode.Absolute))
            self.add_encoder(111, "Loop_Start_Encoder", map_mode=(MapMode.Absolute))
            self.add_encoder(116, "Loop_End_Encoder", map_mode=(MapMode.Absolute))
            self.add_encoder(117, "Scene_Selection_Encoder", map_mode=(MapMode.Absolute))

            self.add_matrix([
             range(36, 44)],
              "Pad_Bank_A",
              msg_type=MIDI_NOTE_TYPE,
              channels=9,
              element_factory=create_rgb_pad)

            self.add_matrix([
             range(44, 52)],
              "Pad_Bank_B",
              msg_type=MIDI_NOTE_TYPE,
              channels=9,
              element_factory=create_rgb_pad)

            self.add_element("Loop_Button", create_rgb_pad, 105)
            self.add_element("Stop_Button", create_rgb_pad, 106)
            self.add_element("Play_Button", create_rgb_pad, 107)
            self.add_element("Record_Button", create_rgb_pad, 108)
            self.add_element("Tap_Tempo_Button", create_rgb_pad, 109)

            self.add_element("Firmware_Element",
              SysexElement,
              sysex_identifier=(SYSEX_HEADER + (2, 0, 64)),
              is_private=True)

            self.logger.info("Elements initialization complete")
        except Exception as e:
            self.logger.error(f"Error initializing Elements: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            raise
