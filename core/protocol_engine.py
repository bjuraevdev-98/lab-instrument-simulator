import json
import logging
from pathlib import Path

from core.device_controller import DeviceController
from core.errors import DeviceError
from core.state_machine import InstrumentState, StateMachine


class ProtocolEngine:
    def __init__(self, protocol_file_path: str):
        self.protocol_file_path = Path(protocol_file_path)
        self.state_machine = StateMachine()
        self.device_controller = DeviceController()
        self.protocol = None
        self.current_step_index = 0

        self._setup_logging()

    def _setup_logging(self):
        logging.basicConfig(
            filename="logs/instrument.log",
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(message)s",
        )

    def load_protocol(self, protocol_id: str):
        with open(self.protocol_file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        for protocol in data["protocols"]:
            if protocol["id"] == protocol_id:
                self.protocol = protocol
                self.state_machine.transition_to(InstrumentState.READY)

                logging.info(f"Loaded protocol: {protocol['name']}")
                print(f"Loaded protocol: {protocol['name']}")
                print(f"State: {self.state_machine.get_state().value}")

                return protocol

        raise ValueError(f"Protocol with id '{protocol_id}' was not found.")

    def run_protocol(self):
        if not self.protocol:
            raise ValueError("No protocol loaded. Please load a protocol first.")

        self.state_machine.transition_to(InstrumentState.RUNNING)

        logging.info(f"Started protocol: {self.protocol['name']}")
        print(f"\nStarted protocol: {self.protocol['name']}")
        print(f"State: {self.state_machine.get_state().value}")

        steps = self.protocol["steps"]

        while self.current_step_index < len(steps):
            step = steps[self.current_step_index]

            try:
                self._execute_step(step)
                self.current_step_index += 1

            except DeviceError as error:
                self._handle_error(error)
                break

        if self.current_step_index == len(steps):
            self.state_machine.transition_to(InstrumentState.COMPLETE)

            logging.info(f"Completed protocol: {self.protocol['name']}")
            print("\nProtocol completed successfully.")
            print(f"State: {self.state_machine.get_state().value}")

    def _execute_step(self, step):
        step_number = step["step_number"]
        step_name = step["name"]
        action = step["action"]
        duration = step["duration_seconds"]

        logging.info(f"Starting step {step_number}: {step_name}")
        print(f"\nStep {step_number}: {step_name}")

        result = self.device_controller.execute_action(action, duration)

        logging.info(f"Completed step {step_number}: {step_name} | Result: {result}")
        print(f"Completed: {step_name}")

    def _handle_error(self, error):
        self.state_machine.transition_to(InstrumentState.ERROR)

        logging.error(f"Protocol error: {error}")
        print(f"\nERROR: {error}")
        print(f"State: {self.state_machine.get_state().value}")
        print("Suggested recovery: retry the failed step or abort the protocol.")

    def retry_current_step(self):
        if self.state_machine.get_state() != InstrumentState.ERROR:
            print("Retry is only available when the instrument is in ERROR state.")
            return

        self.state_machine.transition_to(InstrumentState.RUNNING)

        logging.info("Retrying current step after error.")
        print("\nRetrying current step...")
        print(f"State: {self.state_machine.get_state().value}")

        self.run_protocol()

    def abort_protocol(self):
        self.state_machine.transition_to(InstrumentState.ABORTED)

        logging.warning(f"Protocol aborted: {self.protocol['name']}")
        print("\nProtocol aborted.")
        print(f"State: {self.state_machine.get_state().value}")
