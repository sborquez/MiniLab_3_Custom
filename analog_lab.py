# uncompyle6 version 3.9.1
# Python bytecode version base 3.7.0 (3394)
# Decompiled from: Python 3.12.2 (main, Feb  6 2024, 20:19:44) [Clang 15.0.0 (clang-1500.1.0.2.5)]
# Embedded file name: output/Live/mac_universal_64_static/Release/python-bundle/MIDI Remote Scripts/MiniLab_3/analog_lab.py
# Compiled at: 2024-03-09 01:30:22
# Size of source mod 2**32: 4124 bytes
from __future__ import absolute_import, print_function, unicode_literals
from itertools import chain
import Live
from ableton.v3.base import SlotGroup, depends, listens
from ableton.v3.control_surface import Component, find_instrument_devices, find_instrument_meeting_requirement
from ableton.v3.live import liveobj_valid
from .midi import ARTURIA_PROGRAM_CLEAR_SCREEN_MESSAGE, ARTURIA_PROGRAM_GENERIC_PARAMETER_FEEDBACK_MESSAGE
from .logger_config import get_logger
ANALOG_LAB_NAME_PREFIX = "Analog Lab"
logger = get_logger('analog_lab')

def tracks_with_analog_lab(song):
    tracks = [track for track in song.tracks if has_analog_lab_instance(track)]
    logger.debug(f"Found {len(tracks)} tracks with Analog Lab instances")
    return tracks


def has_analog_lab_instance(track):
    instance = find_instrument_meeting_requirement((lambda d: isinstance(d, Live.PluginDevice.PluginDevice) and d.name.startswith(ANALOG_LAB_NAME_PREFIX)), track)
    has_instance = liveobj_valid(instance)
    if has_instance:
        logger.debug(f"Track '{track.name}' has Analog Lab instance: {instance.name}")
    return has_instance


def track_can_receive_midi(track):
    """Check if a track can receive MIDI input."""
    try:
        can_receive = track.can_be_armed and (track.arm or track.implicit_arm)
        logger.debug(f"Track '{track.name}' can receive MIDI: {can_receive}")
        return can_receive
    except Exception as e:
        logger.warning(f"Error checking if track '{track.name}' can receive MIDI: {e}")
        return False


class AnalogLabComponent(Component):

    @depends(send_midi=None)
    def __init__(self, *a, send_midi=None, **k):
        (super().__init__)(*a, **k)
        logger.info("Initializing AnalogLabComponent")
        self._send_midi = send_midi
        self._AnalogLabComponent__on_tracks_changed.subject = self.song
        self._init_slot_groups()
        self._analog_lab_connected = False
        logger.debug("AnalogLabComponent initialized, calling update()")
        self.update()

    def _init_slot_groups(self):
        logger.debug("Initializing slot groups for AnalogLabComponent")
        self._track_slot_groups = []
        for event in ('arm', 'implicit_arm', 'input_routing_type', 'current_monitoring_state',
                      'is_frozen'):
            self._track_slot_groups.append(self.register_disconnectable(SlotGroup(self.update, event)))

        self._rack_slot_group = self.register_disconnectable(SlotGroup(self.update, "chains"))
        self._chain_slot_group = self.register_disconnectable(SlotGroup(self.update, "devices"))
        logger.debug(f"Initialized {len(self._track_slot_groups)} track slot groups, rack and chain slot groups")

    @listens("tracks")
    def __on_tracks_changed(self):
        logger.info("Tracks changed, updating AnalogLabComponent")
        self.update()

    def update(self, *_):
        logger.debug("AnalogLabComponent update() called")
        super().update()
        analog_lab_tracks = tracks_with_analog_lab(self.song)
        logger.debug(f"Found {len(analog_lab_tracks)} Analog Lab tracks for update")
        self._update_analog_lab_connected(analog_lab_tracks)
        self._update_listeners(analog_lab_tracks)

    def _update_listeners(self, analog_lab_tracks):
        logger.debug(f"Updating listeners for {len(analog_lab_tracks)} Analog Lab tracks")
        for slot_group in self._track_slot_groups:
            slot_group.replace_subjects(analog_lab_tracks)

        racks, chains = [], []
        for track in analog_lab_tracks:
            devices = list(find_instrument_devices(track))
            racks.extend((d for d in devices if d.can_have_chains))
            chains.extend(chain([track], *[d.chains for d in racks]))

        logger.debug(f"Found {len(racks)} racks and {len(chains)} chains for listener updates")
        self._rack_slot_group.replace_subjects(racks)
        self._chain_slot_group.replace_subjects(chains)

    def _update_analog_lab_connected(self, analog_lab_tracks):
        logger.debug(f"Checking Analog Lab connection status for {len(analog_lab_tracks)} tracks")
        if analog_lab_tracks and any((track_can_receive_midi(t) for t in analog_lab_tracks)):
            if not self._analog_lab_connected:
                logger.info("Analog Lab connected - tracks found that can receive MIDI")
                self._analog_lab_connected = True
        else:
            if self._analog_lab_connected:
                logger.info("Analog Lab disconnected - no tracks can receive MIDI")
                self._analog_lab_connected = False
                self._disconnect_analog_lab()

    def _disconnect_analog_lab(self):
        logger.info("Disconnecting Analog Lab - sending clear screen and parameter feedback messages")
        try:
            if self._send_midi:
                self._send_midi(ARTURIA_PROGRAM_CLEAR_SCREEN_MESSAGE)
                logger.debug("Sent ARTURIA_PROGRAM_CLEAR_SCREEN_MESSAGE")
                self._send_midi(ARTURIA_PROGRAM_GENERIC_PARAMETER_FEEDBACK_MESSAGE)
                logger.debug("Sent ARTURIA_PROGRAM_GENERIC_PARAMETER_FEEDBACK_MESSAGE")
            else:
                logger.warning("send_midi function is None, cannot send disconnect messages")
        except Exception as e:
            logger.error(f"Error sending Analog Lab disconnect messages: {e}")

    def get_connection_status(self):
        """Get the current Analog Lab connection status for debugging."""
        status = {
            'connected': self._analog_lab_connected,
            'analog_lab_tracks': len(tracks_with_analog_lab(self.song)),
            'send_midi_available': self._send_midi is not None
        }
        logger.debug(f"Analog Lab connection status: {status}")
        return status