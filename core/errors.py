class DeviceError(Exception):
    """Base exception for simulated device errors."""
    pass


class DeviceTimeoutError(DeviceError):
    """Raised when a simulated device action times out."""
    pass


class InvalidStateTransitionError(Exception):
    """Raised when the protocol tries to move to an invalid state."""
    pass