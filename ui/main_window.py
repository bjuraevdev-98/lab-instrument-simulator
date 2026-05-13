import json
from pathlib import Path
from storage.run_history_store import RunHistoryStore

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ui.protocol_worker import ProtocolWorker


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.protocol_file_path = "data/protocols.json"
        self.worker = None

        self.setWindowTitle("Lab Instrument Workflow Simulator")
        self.setMinimumSize(900, 650)

        self._build_ui()
        self._load_protocols()

    def _build_ui(self):
        central_widget = QWidget()
        main_layout = QVBoxLayout()

        title = QLabel("Lab Instrument Workflow Simulator")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("titleLabel")

        subtitle = QLabel("Touchscreen-style protocol execution interface")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setObjectName("subtitleLabel")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        protocol_card = self._build_protocol_card()
        status_card = self._build_status_card()
        controls_card = self._build_controls_card()
        logs_card = self._build_logs_card()

        grid = QGridLayout()
        grid.addWidget(protocol_card, 0, 0)
        grid.addWidget(status_card, 0, 1)
        grid.addWidget(controls_card, 1, 0)
        grid.addWidget(logs_card, 1, 1)

        main_layout.addLayout(grid)

        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        self._apply_styles()

    def _build_protocol_card(self):
        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout()

        label = QLabel("Protocol Setup")
        label.setObjectName("cardTitle")

        self.protocol_dropdown = QComboBox()
        self.protocol_dropdown.setMinimumHeight(45)

        self.protocol_description = QLabel("Select a protocol to begin.")
        self.protocol_description.setWordWrap(True)
        self.protocol_description.setObjectName("descriptionLabel")

        layout.addWidget(label)
        layout.addWidget(self.protocol_dropdown)
        layout.addWidget(self.protocol_description)

        card.setLayout(layout)
        return card

    def _build_status_card(self):
        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout()

        label = QLabel("Instrument Status")
        label.setObjectName("cardTitle")

        self.state_label = QLabel("State: IDLE")
        self.state_label.setObjectName("stateLabel")

        self.current_step_label = QLabel("Current Step: None")
        self.current_step_label.setWordWrap(True)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setMinimumHeight(35)

        layout.addWidget(label)
        layout.addWidget(self.state_label)
        layout.addWidget(self.current_step_label)
        layout.addWidget(self.progress_bar)

        card.setLayout(layout)
        return card

    def _build_controls_card(self):
        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout()

        label = QLabel("Controls")
        label.setObjectName("cardTitle")

        button_layout_1 = QHBoxLayout()
        button_layout_2 = QHBoxLayout()

        self.start_button = QPushButton("Start")
        self.pause_button = QPushButton("Pause")
        self.resume_button = QPushButton("Resume")
        self.retry_button = QPushButton("Retry")
        self.abort_button = QPushButton("Abort")
        self.history_button = QPushButton("Run History")

        buttons = [
            self.start_button,
            self.pause_button,
            self.resume_button,
            self.retry_button,
            self.abort_button,
            self.history_button
        ]

        for button in buttons:
            button.setMinimumHeight(55)

        self.pause_button.setEnabled(False)
        self.resume_button.setEnabled(False)
        self.retry_button.setEnabled(False)
        self.abort_button.setEnabled(False)

        self.start_button.clicked.connect(self.start_protocol)
        self.pause_button.clicked.connect(self.pause_protocol)
        self.resume_button.clicked.connect(self.resume_protocol)
        self.retry_button.clicked.connect(self.retry_protocol)
        self.abort_button.clicked.connect(self.abort_protocol)
        self.history_button.clicked.connect(self.show_run_history)

        button_layout_1.addWidget(self.start_button)
        button_layout_1.addWidget(self.pause_button)
        button_layout_1.addWidget(self.resume_button)

        button_layout_2.addWidget(self.retry_button)
        button_layout_2.addWidget(self.abort_button)
        button_layout_2.addWidget(self.history_button)

        layout.addWidget(label)
        layout.addLayout(button_layout_1)
        layout.addLayout(button_layout_2)

        card.setLayout(layout)
        return card

    def _build_logs_card(self):
        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout()

        label = QLabel("Event Logs")
        label.setObjectName("cardTitle")

        self.logs_box = QTextEdit()
        self.logs_box.setReadOnly(True)
        self.logs_box.setMinimumHeight(260)

        layout.addWidget(label)
        layout.addWidget(self.logs_box)

        card.setLayout(layout)
        return card

    def _load_protocols(self):
        protocol_path = Path(self.protocol_file_path)

        with open(protocol_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        self.protocol_dropdown.clear()

        for protocol in data["protocols"]:
            self.protocol_dropdown.addItem(protocol["name"], protocol["id"])

        self.protocol_dropdown.currentIndexChanged.connect(
            self._update_protocol_description
        )
        self._update_protocol_description()

    def _update_protocol_description(self):
        selected_protocol_id = self.protocol_dropdown.currentData()

        with open(self.protocol_file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        for protocol in data["protocols"]:
            if protocol["id"] == selected_protocol_id:
                self.protocol_description.setText(protocol["description"])
                return

    def start_protocol(self):
        selected_protocol_id = self.protocol_dropdown.currentData()

        self.logs_box.clear()
        self.progress_bar.setValue(0)
        self.current_step_label.setText("Current Step: Preparing protocol...")

        self.worker = ProtocolWorker(
            protocol_file_path=self.protocol_file_path,
            protocol_id=selected_protocol_id,
        )

        self.worker.log_signal.connect(self.append_log)
        self.worker.state_signal.connect(self.update_state)
        self.worker.step_signal.connect(self.update_step)
        self.worker.progress_signal.connect(self.update_progress)
        self.worker.error_signal.connect(self.show_error)
        self.worker.finished_signal.connect(self.protocol_finished)

        self.worker.start()

        self.start_button.setEnabled(False)
        self.pause_button.setEnabled(True)
        self.resume_button.setEnabled(False)
        self.retry_button.setEnabled(False)
        self.abort_button.setEnabled(True)
        self.protocol_dropdown.setEnabled(False)

    def pause_protocol(self):
        if self.worker:
            self.worker.pause()

        self.pause_button.setEnabled(False)
        self.resume_button.setEnabled(True)

    def resume_protocol(self):
        if self.worker:
            self.worker.resume()

        self.pause_button.setEnabled(True)
        self.resume_button.setEnabled(False)

    def retry_protocol(self):
        if self.worker:
            self.retry_button.setEnabled(False)
            self.pause_button.setEnabled(True)
            self.abort_button.setEnabled(True)
            self.worker.retry_after_error()

    def abort_protocol(self):
        if self.worker:
            self.worker.abort()

        self.abort_button.setEnabled(False)
        self.pause_button.setEnabled(False)
        self.resume_button.setEnabled(False)
        self.retry_button.setEnabled(False)

    def append_log(self, message: str):
        self.logs_box.append(message)

    def update_state(self, state: str):
        self.state_label.setText(f"State: {state}")

        if state == "ERROR":
            self.pause_button.setEnabled(False)
            self.resume_button.setEnabled(False)
            self.retry_button.setEnabled(True)
            self.abort_button.setEnabled(True)

        elif state == "COMPLETE":
            self.start_button.setEnabled(True)
            self.pause_button.setEnabled(False)
            self.resume_button.setEnabled(False)
            self.retry_button.setEnabled(False)
            self.abort_button.setEnabled(False)
            self.protocol_dropdown.setEnabled(True)

        elif state == "ABORTED":
            self.start_button.setEnabled(True)
            self.pause_button.setEnabled(False)
            self.resume_button.setEnabled(False)
            self.retry_button.setEnabled(False)
            self.abort_button.setEnabled(False)
            self.protocol_dropdown.setEnabled(True)

    def update_step(self, step: str):
        self.current_step_label.setText(f"Current Step: {step}")

    def update_progress(self, progress: int):
        self.progress_bar.setValue(progress)

    def show_error(self, error_message: str):
        QMessageBox.warning(
            self,
            "Instrument Error",
            f"An instrument error occurred:\n\n{error_message}\n\nYou can retry the step or abort the protocol.",
        )

    def protocol_finished(self):
        self.start_button.setEnabled(True)
        self.pause_button.setEnabled(False)
        self.resume_button.setEnabled(False)
        self.abort_button.setEnabled(False)
        self.protocol_dropdown.setEnabled(True)

    def show_run_history(self):
        store = RunHistoryStore()
        runs = store.get_recent_runs(limit=5)

        if not runs:
            QMessageBox.information(
                self,
                "Run History",
                "No protocol runs have been saved yet."
            )
            return

        history_text = ""

        for run in runs:
            history_text += (
                f"Run ID: {run['run_id']}\n"
                f"Protocol: {run['protocol_name']}\n"
                f"Started: {run['started_at']}\n"
                f"Ended: {run['ended_at']}\n"
                f"Status: {run['status']}\n"
                f"Completed Steps: {run['completed_steps']} / {run['total_steps']}\n"
                f"Error: {run['error_message']}\n"
                "-----------------------------\n"
            )

        QMessageBox.information(
            self,
            "Recent Run History",
            history_text
        )

    def _apply_styles(self):
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #f4f6f8;
            }

            QLabel#titleLabel {
                font-size: 28px;
                font-weight: bold;
                padding: 12px;
            }

            QLabel#subtitleLabel {
                font-size: 15px;
                color: #555;
                padding-bottom: 10px;
            }

            QFrame#card {
                background-color: white;
                border-radius: 14px;
                padding: 18px;
                border: 1px solid #d9dee3;
            }

            QLabel#cardTitle {
                font-size: 18px;
                font-weight: bold;
                margin-bottom: 8px;
            }

            QLabel#stateLabel {
                font-size: 20px;
                font-weight: bold;
                padding: 10px;
                background-color: #eef3f7;
                border-radius: 8px;
            }

            QLabel#descriptionLabel {
                color: #444;
                font-size: 14px;
            }

            QPushButton {
                font-size: 16px;
                font-weight: bold;
                border-radius: 10px;
                padding: 12px;
                background-color: #e6ebf0;
                border: 1px solid #cfd6dd;
            }

            QPushButton:hover {
                background-color: #dce4ec;
            }

            QPushButton:disabled {
                background-color: #f0f0f0;
                color: #999;
            }

            QComboBox {
                font-size: 16px;
                padding: 8px;
                border-radius: 8px;
                border: 1px solid #cfd6dd;
                background-color: white;
            }

            QProgressBar {
                font-size: 15px;
                border-radius: 8px;
                border: 1px solid #cfd6dd;
                text-align: center;
                background-color: #f0f2f4;
            }

            QProgressBar::chunk {
                border-radius: 8px;
                background-color: #4d8fd6;
            }

            QTextEdit {
                font-size: 14px;
                border-radius: 8px;
                border: 1px solid #cfd6dd;
                background-color: #fbfbfb;
            }
            """
        )
