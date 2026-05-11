from enum import Enum
from core.errors import InvalidStateTransitionError


class InstrumentState(Enum):
    IDLE = "IDLE"
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    ERROR = "ERROR"
    COMPLETE = "COMPLETE"
    ABORTED = "ABORTED"


class StateMachine:
    def __init__(self):
        self.current_state = InstrumentState.IDLE

        self.allowed_transitions = {
            InstrumentState.IDLE: [InstrumentState.READY],
            InstrumentState.READY: [InstrumentState.RUNNING, InstrumentState.ABORTED],
            InstrumentState.RUNNING: [
                InstrumentState.PAUSED,
                InstrumentState.ERROR,
                InstrumentState.COMPLETE,
                InstrumentState.ABORTED,
            ],
            InstrumentState.PAUSED: [InstrumentState.RUNNING, InstrumentState.ABORTED],
            InstrumentState.ERROR: [InstrumentState.RUNNING, InstrumentState.ABORTED],
            InstrumentState.COMPLETE: [InstrumentState.IDLE],
            InstrumentState.ABORTED: [InstrumentState.IDLE],
        }

    def transition_to(self, new_state: InstrumentState):
        allowed_states = self.allowed_transitions.get(self.current_state, [])

        if new_state not in allowed_states:
            raise InvalidStateTransitionError(
                f"Invalid transition from {self.current_state.value} to {new_state.value}"
            )

        previous_state = self.current_state
        self.current_state = new_state

        return previous_state, self.current_state

    def get_state(self):
        return self.current_state
