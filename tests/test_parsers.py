import pytest

from src.utils.parsers import (
    parse_float,
    parse_int,
    parse_percentage,
)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("3.09", 3.09),
        (3.09, 3.09),
        (0, 0.0),
        ("0.00", 0.0),
        (-1.5, -1.5),
        (None, None),
        ("N/A", None),
        ("", None),
        ("NaN", None),
        ("inf", None),
        (True, None),
    ],
)
def test_parse_float(value, expected):
    assert parse_float(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (18, 18),
        ("18", 18),
        (18.0, 18),
        (18.5, None),
        ("18.5", None),
        (0, 0),
        (-1, None),
        (None, None),
        ("N/A", None),
        (True, None),
    ],
)
def test_parse_int(value, expected):
    assert parse_int(
        value,
        minimum=0,
    ) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        ("59%", 59.0),
        ("63%", 63.0),
        (" 41% ", 41.0),
        ("0%", 0.0),
        ("100%", 100.0),
        (59, 59.0),
        ("101%", None),
        ("-1%", None),
        (None, None),
        ("N/A", None),
        (True, None),
    ],
)
def test_parse_percentage(value, expected):
    assert parse_percentage(value) == expected


def test_parse_float_minimum():
    assert parse_float(-1, minimum=0) is None


def test_parse_float_maximum():
    assert parse_float(101, maximum=100) is None