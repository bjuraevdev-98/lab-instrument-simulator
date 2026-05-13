import pytest

from core.errors import InvalidStateTransitionError
from core.state_machine import InstrumentState, StateMachine


def test_idle_to_ready_is_valid():
    machine = StateMachine()

    previous_state, current_state = machine.transition_to(InstrumentState.READY)

    assert previous_state == InstrumentState.IDLE
    assert current_state == InstrumentState.READY
    assert machine.get_state() == InstrumentState.READY


def test_ready_to_running_is_valid():
    machine = StateMachine()

    machine.transition_to(InstrumentState.READY)
    machine.transition_to(InstrumentState.RUNNING)

    assert machine.get_state() == InstrumentState.RUNNING


def test_running_to_error_is_valid():
    machine = StateMachine()

    machine.transition_to(InstrumentState.READY)
    machine.transition_to(InstrumentState.RUNNING)
    machine.transition_to(InstrumentState.ERROR)

    assert machine.get_state() == InstrumentState.ERROR


def test_idle_to_complete_is_invalid():
    machine = StateMachine()

    with pytest.raises(InvalidStateTransitionError):
        machine.transition_to(InstrumentState.COMPLETE)