from math import isfinite


def parse_float(
    value: object,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
) -> float | None:
    """Convert a value to a finite floating-point number."""

    if value is None or isinstance(value, bool):
        return None

    try:
        number = float(value)

    except (ValueError, TypeError, OverflowError):
        return None

    if not isfinite(number):
        return None

    if minimum is not None and number < minimum:
        return None

    if maximum is not None and number > maximum:
        return None

    return number


def parse_int(
    value: object,
    *,
    minimum: int | None = None,
    maximum: int | None = None,
) -> int | None:
    """Convert a value to an integer without truncation."""

    number = parse_float(
        value,
        minimum=minimum,
        maximum=maximum,
    )

    if number is None or not number.is_integer():
        return None

    return int(number)


def parse_percentage(value: object) -> float | None:
    """Convert a percentage to a number between 0 and 100."""

    if isinstance(value, str):
        value = value.strip().removesuffix("%").strip()

    return parse_float(
        value,
        minimum=0,
        maximum=100,
    )