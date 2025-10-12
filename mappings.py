# uncompyle6 version 3.9.1
# Python bytecode version base 3.7.0 (3394)
# Decompiled from: Python 3.12.2 (main, Feb  6 2024, 20:19:44) [Clang 15.0.0 (clang-1500.1.0.2.5)]
# Embedded file name: output/Live/mac_universal_64_static/Release/python-bundle/MIDI Remote Scripts/MiniLab_3/mappings.py
# Compiled at: 2024-03-09 01:30:22
# Size of source mod 2**32: 3112 bytes
from __future__ import absolute_import, print_function, unicode_literals

try:
    from ableton.v3.control_surface.mode import select_mode_for_main_view, MomentaryBehaviour
except ImportError:
    from .local_ableton.v3.control_surface.mode import select_mode_for_main_view, MomentaryBehaviour

from .midi import PAD_TRANSLATION_CHANNEL
from .logger_config import get_logger

logger = get_logger("Mappings")


def translate_pad_banks(cs):
    def inner():
        try:
            logger.info("=== USER MODE: translate_pad_banks ACTIVATED ===")
            for i, pad in enumerate(cs.elements.pad_bank_a_raw + cs.elements.pad_bank_b_raw):
                try:
                    pad.set_channel(PAD_TRANSLATION_CHANNEL)
                    logger.debug(f"Translated pad {i}: {pad.name}")
                except Exception as e:
                    logger.error(f"Error translating pad {i}: {e}")
        except Exception as e:
            logger.error(f"Error in translate_pad_banks: {e}")

    return inner


def realign_encoder_values(cs):
    def inner():
        try:
            logger.info("=== MAIN MODE: realign_encoder_values ACTIVATED ===")
            for i, encoder in enumerate(cs.elements.encoders_raw):
                try:
                    encoder.realign_value()
                except Exception as e:
                    logger.error(f"Error realigning encoder {i}: {e}")

        except Exception as e:
            logger.error(f"Error in realign_encoder_values: {e}")

    return inner


def create_mappings(cs):
    logger.debug("Creating control surface mappings...")

    try:
        mappings = {
            "View_Based_Recording": dict(
                record_button="record_button",
            ),
            "Transport": dict(
                loop_button="loop_button",
                play_button="play_button",
                stop_button="stop_button",
            ),
            "Encoders_Modes": dict(
                mixer=dict(
                    modes=[
                        dict(component="Mixer",
                            target_track_arm_button="tap_tempo_button",
                            target_track_pan_control="pan_fader",
                            target_track_send_a_control="send_a_fader",
                            target_track_send_b_control="send_b_fader",
                            target_track_volume_control="volume_fader",
                        ),
                        dict(component="Device",
                            parameter_controls="encoders",
                        ),
                    ],
                ),
                control=dict(
                    modes=[
                        dict(
                            component="Control_Encoders",
                            tempo="tempo_encoder",
                            cue_volume="cue_volume_encoder",
                            clip_groove_selection="clip_groove_selection_encoder",
                            global_groove="global_groove_encoder",
                            track_selection="track_selection_encoder",
                            loop_start="loop_start_encoder",
                            loop_end="loop_end_encoder",
                            scene_selection="scene_selection_encoder",
                        ),
                        dict(component="Mixer",
                            target_track_arm_button="tap_tempo_button",
                        ),
                    ],
                    behaviour=MomentaryBehaviour(),
                ),
                control_button="shift_button",
            ),
            "View_Control": dict(),
            "Display_Modes": dict(
                session=(
                    dict(
                        modes=[
                            dict(
                                component="Session_Encoder",
                                encoder="display_encoder",
                                shifted_encoder="shifted_display_encoder",
                                button="display_encoder_button",
                                shift_button="shifted_display_encoder_button",
                            ),
                        ],
                        selector=(select_mode_for_main_view("Session")),
                    )
                ),
                arrangement=(
                    dict(
                        modes=[
                            dict(
                                component="Transport",
                                arrangement_position_encoder="display_encoder",
                                play_toggle_button="display_encoder_button",
                            )
                        ],
                        selector=(select_mode_for_main_view("Arranger")),
                    )
                ),
            ),
            "Main_Modes": dict(
                mode_selection_control="firmware_element",
                user=(
                    dict(
                        modes=[
                            translate_pad_banks(cs),
                        ]
                    )
                ),
                main=(
                    dict(
                        modes=[
                            realign_encoder_values(cs),
                            dict(component="Session"),
                            dict(component="Drum_Group", matrix="pad_bank_b"),
                        ]
                    )
                ),
            ),
        }
        return mappings
    except Exception as e:
        logger.error(f"Error creating mappings: {e}")
