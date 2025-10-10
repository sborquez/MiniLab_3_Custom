# uncompyle6 version 3.9.1
# Python bytecode version base 3.7.0 (3394)
# Decompiled from: Python 3.12.2 (main, Feb  6 2024, 20:19:44) [Clang 15.0.0 (clang-1500.1.0.2.5)]
# Embedded file name: output/Live/mac_universal_64_static/Release/python-bundle/MIDI Remote Scripts/MiniLab_3/drum_group.py
# Compiled at: 2024-03-09 01:30:22
# Size of source mod 2**32: 592 bytes
from __future__ import absolute_import, print_function, unicode_literals
try:
    from ableton.v3.control_surface.components import DrumGroupComponent as DrumGroupComponentBase
    from ableton.v3.control_surface.controls import PlayableControl
except ImportError:
    from .local_ableton.v3.control_surface.components import DrumGroupComponent as DrumGroupComponentBase
    from .local_ableton.v3.control_surface.controls import PlayableControl

from .logger_config import get_logger

class DrumGroupComponent(DrumGroupComponentBase):

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.logger = get_logger('DrumGroupComponent')
        self.logger.info("DrumGroupComponent initialized")

    def set_matrix(self, matrix):
        self.logger.info(f"Setting drum group matrix with {len(matrix)} buttons")
        super().set_matrix(matrix)
        for i, button in enumerate(self.matrix):
            button.set_mode(PlayableControl.Mode.playable_and_listenable)
            button.pressed_color = "DrumGroup.PadPressed"
            self.logger.debug(f"Configured drum pad {i}: {button.name}")
        self.logger.info("Drum group matrix setup complete")
