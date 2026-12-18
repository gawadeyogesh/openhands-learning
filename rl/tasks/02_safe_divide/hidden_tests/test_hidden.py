import pytest

from app.calculator import divide


def test_basic():
    assert divide(10, 2) == 5


def test_float_result():
    assert divide(1, 4) == 0.25


def test_zero_raises():
    with pytest.raises(ValueError):
        divide(1, 0)
