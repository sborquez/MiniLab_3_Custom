from ableton.v3.base import clamp
from ableton.v3.control_surface import Component
from ableton.v3.control_surface.controls import MappedControl

MAX_VALUE = 127
MAX_GROOVE_AMOUNT = 1.3
LOOP_STEP = 0.0625
MIN_LOOP_LENGTH = 0.1


class ControlEncodersComponent(Component):
    """Functions of the 8 encoders while Shift is held.

    The hardware sends absolute values (0-127). Cue volume and global groove use
    them directly; the rest only use the direction of the turn.
    """

    tempo = MappedControl()
    cue_volume = MappedControl()
    clip_groove_selection = MappedControl()
    global_groove = MappedControl()
    track_selection = MappedControl()
    loop_start = MappedControl()
    loop_end = MappedControl()
    scene_selection = MappedControl()

    def __init__(self, name="Control_Encoders", *a, **k):
        self._last_values = {}
        super().__init__(*a, name=name, **k)

    def forget_last_values(self):
        """The encoders move while Shift is up, so old values say nothing about direction."""
        self._last_values.clear()

    def _direction(self, encoder_name, value):
        previous = self._last_values.get(encoder_name)
        self._last_values[encoder_name] = value
        # At either end the hardware keeps repeating the same value.
        if value == MAX_VALUE:
            return 1
        if value == 0:
            return -1
        if previous is None or value == previous:
            return 0
        return 1 if value > previous else -1

    def _highlighted_clip(self):
        slot = self.song.view.highlighted_clip_slot
        return slot.clip if slot and slot.has_clip else None

    @staticmethod
    def _neighbour(items, current, direction):
        index = items.index(current) if current in items else 0
        return items[clamp(index + direction, 0, len(items) - 1)]

    @tempo.value
    def tempo(self, value, _):
        self.song.tempo = clamp(self.song.tempo + self._direction("tempo", value), 20.0, 999.0)

    @cue_volume.value
    def cue_volume(self, value, _):
        self.song.master_track.mixer_device.cue_volume.value = value / MAX_VALUE

    @global_groove.value
    def global_groove(self, value, _):
        self.song.groove_amount = value / MAX_VALUE * MAX_GROOVE_AMOUNT

    @clip_groove_selection.value
    def clip_groove_selection(self, value, _):
        direction = self._direction("clip_groove_selection", value)
        clip = self._highlighted_clip()
        grooves = list(self.song.groove_pool.grooves)
        if not (direction and clip and grooves):
            return
        options = [None, *grooves]
        index = options.index(clip.groove) if clip.groove in options else 0
        clip.groove = options[(index + direction) % len(options)]

    @track_selection.value
    def track_selection(self, value, _):
        direction = self._direction("track_selection", value)
        if direction:
            view = self.song.view
            view.selected_track = self._neighbour(
                list(self.song.visible_tracks), view.selected_track, direction
            )

    @scene_selection.value
    def scene_selection(self, value, _):
        direction = self._direction("scene_selection", value)
        if direction:
            view = self.song.view
            view.selected_scene = self._neighbour(
                list(self.song.scenes), view.selected_scene, direction
            )

    @loop_start.value
    def loop_start(self, value, _):
        direction = self._direction("loop_start", value)
        clip = self._highlighted_clip()
        if direction and clip:
            start = max(clip.start_marker, clip.loop_start + direction * LOOP_STEP)
            clip.loop_start = min(start, clip.loop_end - MIN_LOOP_LENGTH)

    @loop_end.value
    def loop_end(self, value, _):
        direction = self._direction("loop_end", value)
        clip = self._highlighted_clip()
        if direction and clip:
            end = max(clip.loop_end + direction * LOOP_STEP, clip.loop_start + MIN_LOOP_LENGTH)
            clip.loop_end = min(end, clip.end_marker)
