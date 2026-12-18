from app.calculator import subtract


def test_basic():
    assert subtract(5, 3) == 2


def test_negative():
    assert subtract(3, 5) == -2


def test_floats():
    assert abs(subtract(1.5, 0.5) - 1.0) < 1e-9
