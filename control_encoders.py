from __future__ import absolute_import, print_function, unicode_literals

from .logger_config import get_logger

try:
    from ableton.v3.control_surface import Component
    from ableton.v3.control_surface.controls import MappedControl
    from ableton.v3.control_surface.display import Renderable
    from ableton.v3.base import clamp
except ImportError:
    from .local_ableton.v3.control_surface import Component
    from .local_ableton.v3.control_surface.controls import MappedControl
    from .local_ableton.v3.control_surface.display import Renderable
    from .local_ableton.v3.base import clamp


class ControlEncodersComponent(Component, Renderable):
    """
    Component for custom encoders - encoder 1 controls tempo with whole number increments.
    Only active when shift is pressed (component is enabled).
    """

    # Define controls for the 8 encoders
    # StepEncoderControl = relative/incremental (gives you +1/-1 steps)
    # MappedControl = absolute (gives raw 0-127 MIDI values)
    tempo = MappedControl()
    global_groove = MappedControl()  # Absolute: map 0-127 to 0-130%
    cue_volume = MappedControl()  # Absolute: map 0-127 to 0-100%
    clip_groove_selection = MappedControl()  # Absolute: map 0-127 to groove index
    track_selection = MappedControl()  # Relative: +1/-1 track
    loop_start = MappedControl()  # Relative: adjust loop start
    loop_end = MappedControl()  # Relative: adjust loop end
    scene_selection = MappedControl()  # Relative: +1/-1 scene

    def __init__(self, name='Control_Encoders', *a, **k):
        super().__init__(*a, name=name, **k)
        self.logger = get_logger('ControlEncoders')

    def to_step(self, prev_value, curr_value) :
        if curr_value > prev_value:
            return 1
        elif curr_value < prev_value:
            return -1
        elif curr_value == 127:
            return 1
        elif curr_value == 0:
            return -1
        else:
            return 0

    # Setter methods - called by the layer system to connect/disconnect controls
    def set_tempo(self, encoder):
        self.tempo.set_control_element(encoder)
        self._tempo_last_value = 0

    def set_global_groove(self, encoder):
        self.global_groove.set_control_element(encoder)

    def set_cue_volume(self, encoder):
        self.cue_volume.set_control_element(encoder)

    def set_clip_groove_selection(self, encoder):
        self.clip_groove_selection.set_control_element(encoder)
        self._clip_groove_selection_last_value = 0

    def set_track_selection(self, encoder):
        self.track_selection.set_control_element(encoder)
        self._track_selection_last_value = 0

    def set_loop_start(self, encoder):
        self.loop_start.set_control_element(encoder)
        self._loop_start_last_value = 0

    def set_loop_end(self, encoder):
        self.loop_end.set_control_element(encoder)
        self._loop_end_last_value = 0

    def set_scene_selection(self, encoder):
        self.scene_selection.set_control_element(encoder)
        self._scene_selection_last_value = 0

    @tempo.value
    def tempo(self, value, _):
        if not self.is_enabled() or not self.song:
            return

        step = self.to_step(self._tempo_last_value, value)
        self._tempo_last_value = value
        self.song.tempo = clamp(self.song.tempo + step, 20.0, 999.0)


    @global_groove.value
    def global_groove(self, value, _):
        if not self.is_enabled() or not self.song:
            return

        # Map 0-127 to 0.0-1.3 (0% to 130%)
        self.song.groove_amount = (value / 127.0) * 1.3

    @cue_volume.value
    def cue_volume(self, value, _):
        if not self.is_enabled() or not self.song:
            return

        # Map 0-127 to 0.0-1.0 (0% to 100%)
        self.song.master_track.mixer_device.cue_volume.value = value / 127.0

    @clip_groove_selection.value
    def clip_groove_selection(self, value, _):
        if not self.is_enabled() or not self.song:
            return

        clip_slot = self.song.view.highlighted_clip_slot
        if not clip_slot or not clip_slot.has_clip:
            return

        clip = clip_slot.clip
        grooves = list(self.song.groove_pool.grooves)

        if not grooves:
            return

        # Calculate step and update last value
        steps = self.to_step(self._clip_groove_selection_last_value, value)
        self._clip_groove_selection_last_value = value

        # Get current groove - including None as option 0
        current_groove = clip.groove

        # Build groove list with None as first option
        groove_options = [None] + grooves

        try:
            current_index = groove_options.index(current_groove)
        except (ValueError, AttributeError):
            current_index = 0

        # Navigate to new groove with wraparound
        new_index = current_index + steps
        if new_index < 0:
            new_index = len(groove_options) - 1
        elif new_index >= len(groove_options):
            new_index = 0

        if new_index != current_index:
            selected_groove = groove_options[new_index]
            clip.groove = selected_groove


    @track_selection.value
    def track_selection(self, value, _):
        if not self.is_enabled() or not self.song:
            return

        tracks = list(self.song.visible_tracks)
        if not tracks:
            return

        current_track = self.song.view.selected_track
        try:
            current_index = tracks.index(current_track)
        except ValueError:
            current_index = 0

        steps = self.to_step(self._track_selection_last_value, value)
        self._track_selection_last_value = value
        new_index = clamp(current_index + steps, 0, len(tracks) - 1)

        if new_index != current_index:
            self.song.view.selected_track = tracks[new_index]

    @loop_start.value
    def loop_start(self, value, _):
        if not self.is_enabled() or not self.song:
            return

        clip_slot = self.song.view.highlighted_clip_slot
        if not clip_slot or not clip_slot.has_clip:
            return

        clip = clip_slot.clip
        steps = self.to_step(self._loop_start_last_value, value)
        self._loop_start_last_value = value

        # Scale the steps to beats (0.0625 beats per step = 1/64th note)
        delta = steps * 0.0625
        new_start = clip.loop_start + delta
        new_start = max(clip.start_marker, new_start)
        new_start = min(new_start, clip.loop_end - 0.1)

        clip.loop_start = new_start

    @loop_end.value
    def loop_end(self, value, _):
        if not self.is_enabled() or not self.song:
            return

        clip_slot = self.song.view.highlighted_clip_slot
        if not clip_slot or not clip_slot.has_clip:
            return

        clip = clip_slot.clip
        steps = self.to_step(self._loop_end_last_value, value)
        self._loop_end_last_value = value

        # Scale the steps to beats (0.0625 beats per step = 1/64th note)
        delta = steps * 0.0625
        new_end = clip.loop_end + delta
        new_end = max(new_end, clip.loop_start + 0.1)
        new_end = min(new_end, clip.end_marker)

        clip.loop_end = new_end

    @scene_selection.value
    def scene_selection(self, value, _):
        if not self.is_enabled() or not self.song:
            return

        scenes = list(self.song.scenes)
        if not scenes:
            return

        current_scene = self.song.view.selected_scene
        try:
            current_index = scenes.index(current_scene)
        except ValueError:
            current_index = 0

        steps = self.to_step(self._scene_selection_last_value, value)
        self._scene_selection_last_value = value
        new_index = clamp(current_index + steps, 0, len(scenes) - 1)

        if new_index != current_index:
            self.song.view.selected_scene = scenes[new_index]


