import random
import time

from core.errors import DeviceTimeoutError


class DeviceController:
    """
    Simulates hardware-level device actions.
    In a real instrument, this layer could communicate with motors,
    sensors, pumps, magnetic modules, or serial hardware.
    """

    def __init__(self, error_rate=0.15):
        self.error_rate = error_rate

    def execute_action(self, action_name: str, duration_seconds: int):
        print(f"Executing hardware action: {action_name}")

        time.sleep(duration_seconds)

        if self._should_simulate_error(action_name):
            raise DeviceTimeoutError(
                f"Simulated timeout while executing action: {action_name}"
            )

        return {
            "action": action_name,
            "status": "SUCCESS"
        }

    def _should_simulate_error(self, action_name: str):
        """
        Simulates occasional hardware failure.
        Avoid random errors during initialization and completion
        to keep the demo cleaner.
        """
        safe_actions = ["initialize_device", "complete_protocol"]

        if action_name in safe_actions:
            return False

        return random.random() < self.error_rate