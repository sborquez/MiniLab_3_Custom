from ableton.v3.control_surface.mode import MomentaryBehaviour, select_mode_for_main_view

from .midi import PAD_TRANSLATION_CHANNEL


CHORD_COLORS = ("Chords.SongOne", "Chords.SongTwo", "Chords.SongThree", "Chords.Empty")


def translate_pad_banks(cs):
    """Send both banks on their own channel, so one track can receive them whatever is selected."""

    def inner():
        for pad in cs.elements.pad_bank_a_raw + cs.elements.pad_bank_b_raw:
            pad.set_channel(PAD_TRANSLATION_CHANNEL)

    return inner


def light_chord_pads(cs):
    """One color for every 4 pads: the chords of each song in the pad progression rack."""

    def inner():
        for index, pad in enumerate(cs.elements.pad_bank_a_raw + cs.elements.pad_bank_b_raw):
            pad.set_light(CHORD_COLORS[index // 4])

    return inner


def realign_encoder_values(cs):
    def inner():
        for encoder in cs.elements.encoders_raw:
            encoder.realign_value()

    return inner


def forget_encoder_directions(cs):
    def inner():
        cs.component_map["Control_Encoders"].forget_last_values()

    return inner


def create_mappings(cs):
    return {
        "View_Based_Recording": dict(record_button="record_button"),
        "Transport": dict(
            loop_button="loop_button",
            play_button="play_button",
            stop_button="stop_button",
        ),
        "Encoders_Modes": dict(
            mixer=dict(
                modes=[
                    dict(
                        component="Mixer",
                        target_track_arm_button="tap_tempo_button",
                        target_track_pan_control="pan_fader",
                        target_track_send_a_control="send_a_fader",
                        target_track_send_b_control="send_b_fader",
                        target_track_volume_control="volume_fader",
                    ),
                    dict(component="Device", parameter_controls="encoders"),
                ],
            ),
            control=dict(
                modes=[
                    forget_encoder_directions(cs),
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
                    dict(component="Mixer", target_track_arm_button="tap_tempo_button"),
                ],
                behaviour=MomentaryBehaviour(),
            ),
            control_button="shift_button",
        ),
        # No controls, but the component must exist to link the session ring to the selection.
        "View_Control": dict(),
        "Display_Modes": dict(
            session=dict(
                modes=[
                    dict(
                        component="Session_Encoder",
                        encoder="display_encoder",
                        shifted_encoder="shifted_display_encoder",
                        button="display_encoder_button",
                        shifted_button="shifted_display_encoder_button",
                    ),
                ],
                selector=select_mode_for_main_view("Session"),
            ),
            arrangement=dict(
                modes=[
                    dict(
                        component="Transport",
                        arrangement_position_encoder="display_encoder",
                        play_toggle_button="display_encoder_button",
                    )
                ],
                selector=select_mode_for_main_view("Arranger"),
            ),
        ),
        "Main_Modes": dict(
            mode_selection_control="firmware_element",
            user=dict(modes=[translate_pad_banks(cs)]),
            main=dict(
                modes=[
                    realign_encoder_values(cs),
                    dict(component="Session"),
                    translate_pad_banks(cs),
                    light_chord_pads(cs),
                ]
            ),
        ),
    }
