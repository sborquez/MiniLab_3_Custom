from ableton.v3.base import clamp
from ableton.v3.control_surface import Component
from ableton.v3.control_surface.controls import ButtonControl, StepEncoderControl


class SessionEncoderComponent(Component):
    """Display encoder in Session view.

    Turn: select track. Press: solo it.
    Shift + turn: select device. Shift + press: switch it on or off.
    """

    encoder = StepEncoderControl(num_steps=64)
    shifted_encoder = StepEncoderControl(num_steps=64)
    button = ButtonControl()
    shifted_button = ButtonControl()

    def __init__(self, name="Session_Encoder", *a, **k):
        super().__init__(*a, name=name, **k)

    @encoder.value
    def encoder(self, value, _):
        song = self.song
        tracks = [*song.tracks, *song.return_tracks, song.master_track]
        song.view.selected_track = self._neighbour(tracks, song.view.selected_track, value)

    @shifted_encoder.value
    def shifted_encoder(self, value, _):
        track = self.song.view.selected_track
        devices = list(track.devices)
        if devices:
            device = self._neighbour(devices, track.view.selected_device, value)
            self.song.view.select_device(device, False)

    @button.pressed
    def button(self, _):
        track = self.song.view.selected_track
        if track != self.song.master_track:
            track.solo = not track.solo

    @shifted_button.pressed
    def shifted_button(self, _):
        device = self.song.view.selected_track.view.selected_device
        if device:
            for parameter in device.parameters:
                if parameter.original_name.startswith("Device On"):
                    parameter.value = float(not parameter.value)
                    break

    @staticmethod
    def _neighbour(items, current, value):
        index = items.index(current) if current in items else 0
        return items[clamp(index + (1 if value > 0 else -1), 0, len(items) - 1)]
