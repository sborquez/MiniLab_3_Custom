# uncompyle6 version 3.9.1
# Python bytecode version base 3.7.0 (3394)
# Decompiled from: Python 3.12.2 (main, Feb  6 2024, 20:19:44) [Clang 15.0.0 (clang-1500.1.0.2.5)]
# Embedded file name: output/Live/mac_universal_64_static/Release/python-bundle/MIDI Remote Scripts/MiniLab_3/__init__.py
# Compiled at: 2024-03-11 15:53:16
# Size of source mod 2**32: 2452 bytes
from __future__ import absolute_import, print_function, unicode_literals

try:
    from ableton.v3.control_surface import ControlSurface, ControlSurfaceSpecification, create_skin
    from ableton.v3.control_surface.capabilities import (
        CONTROLLER_ID_KEY,
        NOTES_CC,
        PORTS_KEY,
        SCRIPT,
        controller_id,
        inport,
        outport,
    )
except ImportError:
    from .local_ableton.v3.control_surface import (
        ControlSurface,
        ControlSurfaceSpecification,
        create_skin,
    )
    from .local_ableton.v3.control_surface.capabilities import (
        CONTROLLER_ID_KEY,
        NOTES_CC,
        PORTS_KEY,
        SCRIPT,
        controller_id,
        inport,
        outport,
    )

# Import logging configuration
from .logger_config import get_logger

# Initialize module-level logger
module_logger = get_logger('MiniLab_3_Module')
module_logger.info("MiniLab_3 custom MIDI Remote Script module loading...")

from .analog_lab import AnalogLabComponent
from .colors import Rgb, Skin
from .display import DisplayComponent
from .drum_group import DrumGroupComponent
from .elements import NUM_SCENES, NUM_TRACKS, Elements
from .mappings import create_mappings
from .midi import CONNECTION_MESSAGE, DISCONNECTION_MESSAGE, REQUEST_PROGRAM_MESSAGE, SYSEX_START
from .transport import TransportComponent

module_logger.info("All module imports completed successfully")
module_logger.debug(f"NUM_TRACKS: {NUM_TRACKS}, NUM_SCENES: {NUM_SCENES}")


def get_capabilities():
    logger = get_logger('Capabilities')
    logger.info("Getting controller capabilities...")

    try:
        capabilities = {
            CONTROLLER_ID_KEY: (
                controller_id(vendor_id=7285, product_ids=[8715], model_name=["Minilab3"])
            ),
            PORTS_KEY: [
                inport(props=[NOTES_CC, SCRIPT]),
                inport(props=[NOTES_CC]),
                outport(props=[NOTES_CC, SCRIPT]),
                outport(props=[NOTES_CC]),
            ],
        }

        logger.info(f"Controller capabilities configured - Vendor ID: 7285, Product ID: 8715")
        logger.debug(f"Ports configured: {len(capabilities[PORTS_KEY])} ports")
        logger.debug(f"Port details: {capabilities[PORTS_KEY]}")

        return capabilities
    except Exception as e:
        logger.error(f"Error getting controller capabilities: {e}")
        logger.error(f"Exception type: {type(e).__name__}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise


def create_instance(c_instance):
    logger = get_logger('Instance')
    logger.info("Creating MiniLab_3 control surface instance...")

    try:
        logger.debug(f"c_instance type: {type(c_instance)}")
        logger.debug(f"c_instance: {c_instance}")

        instance = MiniLab_3(Specification, c_instance=c_instance)
        logger.info("MiniLab_3 control surface instance created successfully")
        return instance
    except Exception as e:
        logger.error(f"Error creating MiniLab_3 instance: {e}")
        logger.error(f"Exception type: {type(e).__name__}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise


class Specification(ControlSurfaceSpecification):
    elements_type = Elements
    control_surface_skin = create_skin(skin=Skin, colors=Rgb)
    link_session_ring_to_track_selection = True
    link_session_ring_to_scene_selection = True
    num_tracks = NUM_TRACKS
    num_scenes = NUM_SCENES
    identity_response_id_bytes = (0, 32, 107, 2, 0, 4)
    create_mappings_function = create_mappings
    hello_messages = (CONNECTION_MESSAGE, REQUEST_PROGRAM_MESSAGE)
    goodbye_messages = (DISCONNECTION_MESSAGE,)
    component_map = {"Drum_Group": DrumGroupComponent, "Transport": TransportComponent}

    def __init__(self, *a, **k):
        logger = get_logger('Specification')
        logger.info("Initializing control surface specification...")

        try:
            super().__init__(*a, **k)
            logger.info("Control surface specification initialized")
            logger.debug(f"Tracks: {self.num_tracks}, Scenes: {self.num_scenes}")
            logger.debug(f"Identity response: {self.identity_response_id_bytes}")
            logger.debug(f"Component map: {list(self.component_map.keys())}")
            logger.debug(f"Hello messages: {len(self.hello_messages)} messages")
            logger.debug(f"Goodbye messages: {len(self.goodbye_messages)} messages")
        except Exception as e:
            logger.error(f"Error initializing specification: {e}")
            logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            raise


class MiniLab_3(ControlSurface):
    def __init__(self, *a, **k):
        self.logger = get_logger('MiniLab_3')
        self.logger.info("MiniLab_3 control surface initializing...")
        try:
            super().__init__(*a, **k)
            self.logger.info("MiniLab_3 control surface initialized successfully")
        except Exception as e:
            self.logger.error(f"Error initializing MiniLab_3: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            raise

    def setup(self):
        self.logger.info("Setting up MiniLab_3 control surface...")

        try:
            self.logger.debug("Calling super().setup()...")
            super().setup()
            self.logger.debug("Super setup completed")
            self.logger.debug("Creating AnalogLabComponent...")
            AnalogLabComponent()
            self.logger.debug("AnalogLabComponent created")
            self.logger.debug("Creating DisplayComponent...")
            display = DisplayComponent(self._identification, self.component_map["Transport"])
            self.logger.debug("DisplayComponent created")

            self.logger.debug("Setting shift button control element...")
            display.shift_button.set_control_element(self.elements.shift_button)
            self.logger.debug("Shift button control element set")

            self.logger.info("MiniLab_3 control surface setup complete")
        except Exception as e:
            self.logger.error(f"Error during MiniLab_3 setup: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            raise

    @staticmethod
    def _should_include_element_in_background(element):
        should_include = "Pad_Bank" not in element.name
        logger = get_logger('MiniLab_3')
        logger.debug(f"Element '{element.name}' background inclusion: {should_include}")
        return should_include

    def _do_send_midi(self, midi_event_bytes):
        try:
            if midi_event_bytes[0] == SYSEX_START:
                self.logger.debug(f"Sending MIDI sysex message: {midi_event_bytes}")
                super()._do_send_midi(midi_event_bytes)
            else:
                self.logger.debug(f"Sending MIDI message: {midi_event_bytes}")
                super()._do_send_midi(midi_event_bytes)
        except Exception as e:
            self.logger.error(f"Error sending MIDI message {midi_event_bytes}: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            self.logger.error(f"Traceback: {traceback.format_exc()}")
            raise
