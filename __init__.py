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
module_logger = get_logger("MiniLab_3_Module")
module_logger.info("MiniLab_3 custom MIDI Remote Script module loading...")

from .analog_lab import AnalogLabComponent
from .colors import Rgb, Skin
from .display import DisplayComponent
from .drum_group import DrumGroupComponent
from .elements import NUM_SCENES, NUM_TRACKS, Elements
from .mappings import create_mappings
from .midi import CONNECTION_MESSAGE, DISCONNECTION_MESSAGE, REQUEST_PROGRAM_MESSAGE, SYSEX_START
from .session_encoder import SessionEncoderComponent
from .transport import TransportComponent
from .control_encoders import ControlEncodersComponent

module_logger.info("All module imports completed successfully")


def get_capabilities():
    logger = get_logger("Capabilities")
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

        return capabilities
    except Exception as e:
        logger.error(f"Error getting controller capabilities: {e}")
        logger.error(f"Exception type: {type(e).__name__}")
        import traceback

        logger.error(f"Traceback: {traceback.format_exc()}")
        raise


def create_instance(c_instance):
    logger = get_logger("Instance")
    logger.info("Creating MiniLab_3 control surface instance...")

    try:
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
    component_map = {
        "Drum_Group": DrumGroupComponent,
        "Transport": TransportComponent,
        "Session_Encoder": SessionEncoderComponent,
        "Control_Encoders": ControlEncodersComponent,
    }

    def __init__(self, *a, **k):
        logger = get_logger("Specification")
        logger.info("Initializing control surface specification...")

        try:
            super().__init__(*a, **k)
            logger.info("Control surface specification initialized")
        except Exception as e:
            logger.error(f"Error initializing specification: {e}")
            logger.error(f"Exception type: {type(e).__name__}")
            import traceback

            logger.error(f"Traceback: {traceback.format_exc()}")
            raise


class MiniLab_3(ControlSurface):
    def __init__(self, *a, **k):
        self.logger = get_logger("MiniLab_3")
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
            super().setup()
            AnalogLabComponent()
            display = DisplayComponent(self._identification, self.component_map["Transport"])
            display.shift_button.set_control_element(self.elements.shift_button)

            # Set shift button for session encoder component
            try:
                # Wait a bit for components to be fully initialized
                import time

                time.sleep(0.1)

                # Try different ways to access the component
                session_encoder = None
                if hasattr(self, "get_component"):
                    session_encoder = self.get_component("Session_Encoder")
                elif hasattr(self, "component_map") and "Session_Encoder" in self.component_map:
                    session_encoder = self.component_map["Session_Encoder"]
                elif hasattr(self, "_components") and "Session_Encoder" in self._components:
                    session_encoder = self._components["Session_Encoder"]

                if session_encoder:
                    session_encoder.set_shift_button(self.elements.shift_button)
                    self.logger.info("Shift button set for SessionEncoderComponent")
                else:
                    self.logger.warning(
                        "SessionEncoderComponent not found - trying alternative approach"
                    )
                    # Try to set it directly through the component map
                    if hasattr(self, "component_map"):
                        self.logger.info(f"Available components: {list(self.component_map.keys())}")
            except Exception as e:
                self.logger.error(f"Error setting shift button for SessionEncoderComponent: {e}")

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
        return should_include

    def _do_send_midi(self, midi_event_bytes):
        try:
            super()._do_send_midi(midi_event_bytes)
        except Exception as e:
            self.logger.error(f"Error sending MIDI message {midi_event_bytes}: {e}")
            self.logger.error(f"Exception type: {type(e).__name__}")
            import traceback

            self.logger.error(f"Traceback: {traceback.format_exc()}")
            raise
