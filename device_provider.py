import Live
from ableton.v3.base import find_if
from ableton.v3.control_surface import DeviceProvider as DeviceProviderBase


class DeviceProvider(DeviceProviderBase):
    def update_device_selection(self):
        """Selecting a track puts the encoders on its instrument, not on a MIDI effect before it."""
        instrument = find_if(
            lambda device: device.type == Live.Device.DeviceType.instrument,
            self.song.view.selected_track.devices,
        )
        if instrument:
            self.select_and_appoint_device(instrument)
        super().update_device_selection()
