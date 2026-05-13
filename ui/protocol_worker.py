import json
import logging
import time
from pathlib import Path

from PyQt6.QtCore import QThread, pyqtSignal

from core.device_controller import DeviceController
from core.state_machine import InstrumentState, StateMachine
from core.errors import DeviceError
from storage.run_history_store import RunHistoryStore


class ProtocolWorker(QThread):
    """
    Runs the lab protocol in a background thread.

    This prevents the PyQt UI from freezing while protocol steps are running.
    """

    log_signal = pyqtSignal(str)
    state_signal = pyqtSignal(str)
    step_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(int)
    error_signal = pyqtSignal(str)
    finished_signal = pyqtSignal()

    def __init__(self, protocol_file_path: str, protocol_id: str):
        super().__init__()
        self.protocol_file_path = Path(protocol_file_path)
        self.protocol_id = protocol_id

        self.state_machine = StateMachine()
        self.device_controller = DeviceController(error_rate=0.15)

        self.protocol = None
        self.current_step_index = 0

        self.run_history_store = RunHistoryStore()
        self.current_run_record = None

        self.is_paused = False
        self.is_aborted = False
        self.has_error = False

        self._setup_logging()

    def _setup_logging(self):
        logging.basicConfig(
            filename="logs/instrument.log",
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(message)s"
        )

    def run(self):
        """
        Main thread execution method.
        QThread automatically calls this when worker.start() is called.
        """
        try:
            self._load_protocol()
            self._run_protocol()

        except Exception as error:
            self._emit_error(f"Unexpected error: {error}")

    def _load_protocol(self):
        with open(self.protocol_file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        for protocol in data["protocols"]:
            if protocol["id"] == self.protocol_id:
                self.protocol = protocol
                self.state_machine.transition_to(InstrumentState.READY)

                self._emit_state()
                self._emit_log(f"Loaded protocol: {protocol['name']}")
                return

        raise ValueError(f"Protocol with id '{self.protocol_id}' was not found.")

    def _run_protocol(self):
        if not self.protocol:
            raise ValueError("No protocol loaded.")

        self.state_machine.transition_to(InstrumentState.RUNNING)
        self._emit_state()
        self._emit_log(f"Started protocol: {self.protocol['name']}")

        steps = self.protocol["steps"]
        total_steps = len(steps)

        if self.current_run_record is None:
            self.current_run_record = self.run_history_store.create_run_record(
            protocol_id=self.protocol["id"],
            protocol_name=self.protocol["name"],
            total_steps=total_steps
            )
            self.run_history_store.save_run_record(self.current_run_record)

        while self.current_step_index < total_steps:
            if self.is_aborted:
                self._abort_protocol()
                return

            while self.is_paused:
                time.sleep(0.2)

                if self.is_aborted:
                    self._abort_protocol()
                    return

            step = steps[self.current_step_index]

            try:
                self._execute_step(step, total_steps)
                self.current_step_index += 1

            except DeviceError as error:
                self.has_error = True
                self.state_machine.transition_to(InstrumentState.ERROR)

                if self.current_run_record:
                    self.run_history_store.update_run_record(
                        run_id=self.current_run_record["run_id"],
                        status="ERROR",
                        completed_steps=self.current_step_index,
                        error_message=str(error)
                    )

                self._emit_state()
                self._emit_error(str(error))
                return

        self.state_machine.transition_to(InstrumentState.COMPLETE)
        self._emit_state()
        self._emit_log(f"Completed protocol: {self.protocol['name']}")
        self.progress_signal.emit(100)

        if self.current_run_record:
            self.run_history_store.update_run_record(
                run_id=self.current_run_record["run_id"],
                status="COMPLETED",
                completed_steps=self.current_step_index,
                error_message=None
            )

        self.finished_signal.emit()

    def _execute_step(self, step, total_steps):
        step_number = step["step_number"]
        step_name = step["name"]
        action = step["action"]
        duration = step["duration_seconds"]

        step_text = f"Step {step_number}: {step_name}"
        self.step_signal.emit(step_text)
        self._emit_log(f"Starting {step_text}")

        self.device_controller.execute_action(action, duration)

        progress = int((step_number / total_steps) * 100)
        self.progress_signal.emit(progress)

        self._emit_log(f"Completed {step_text}")

    def pause(self):
        if self.state_machine.get_state() == InstrumentState.RUNNING:
            self.is_paused = True
            self.state_machine.transition_to(InstrumentState.PAUSED)
            self._emit_state()
            self._emit_log("Protocol paused.")

    def resume(self):
        if self.state_machine.get_state() == InstrumentState.PAUSED:
            self.is_paused = False
            self.state_machine.transition_to(InstrumentState.RUNNING)
            self._emit_state()
            self._emit_log("Protocol resumed.")

    def abort(self):
        self.is_aborted = True

    def retry_after_error(self):
        if self.state_machine.get_state() == InstrumentState.ERROR:
            self.has_error = False
            self.state_machine.transition_to(InstrumentState.RUNNING)
            self._emit_state()
            self._emit_log("Retrying after error.")
            self._run_protocol()

    def _abort_protocol(self):
        try:
            current_state = self.state_machine.get_state()

            if current_state != InstrumentState.ABORTED:
                self.state_machine.transition_to(InstrumentState.ABORTED)

        except Exception:
            pass

        self._emit_state()
        self._emit_log("Protocol aborted.")

        if self.current_run_record:
            self.run_history_store.update_run_record(
                run_id=self.current_run_record["run_id"],
                status="ABORTED",
                completed_steps=self.current_step_index,
                error_message=None
            )

        self.finished_signal.emit()

    def _emit_log(self, message: str):
        logging.info(message)
        self.log_signal.emit(message)

    def _emit_error(self, message: str):
        logging.error(message)
        self.log_signal.emit(f"ERROR: {message}")
        self.error_signal.emit(message)

    def _emit_state(self):
        self.state_signal.emit(self.state_machine.get_state().value)