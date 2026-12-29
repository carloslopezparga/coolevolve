import pytest

from coolevolve.plant import Period

FIXED = 'def controller(obs, memory):\n    return {{"room": {}, "water": {}, "air": {}}}\n'


@pytest.fixture
def fixed():
    """The text of a controller that always asks for the same."""
    return FIXED.format


@pytest.fixture
def july():
    return (Period(7, 1, 7, 7),)
