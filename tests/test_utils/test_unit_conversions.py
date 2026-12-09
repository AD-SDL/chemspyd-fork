from hypothesis import given
from hypothesis.strategies import floats, integers
from scipy.constants import mmHg, bar, torr

from chemspyd.utils import UnitConverter


@given(
    floats(allow_nan=False, allow_infinity=False), integers(min_value=1, max_value=10)
)
def test_temperature(value: float, precision: int) -> None:
    assert UnitConverter()(
        "temperature", value, source_unit="C", target_unit="C", precision=precision
    ) == round(value, precision)
    assert UnitConverter()(
        "temperature", value, source_unit="K", target_unit="K", precision=precision
    ) == round(value, precision)
    assert UnitConverter()(
        "temperature", value, source_unit="K", target_unit="C", precision=precision
    ) == round(value - 273.15, precision)
    assert UnitConverter()(
        "temperature", value, source_unit="C", target_unit="K", precision=precision
    ) == round(value + 273.15, precision)


@given(
    floats(min_value=0, max_value=1_000_000, allow_nan=False, allow_infinity=False),
    integers(min_value=1, max_value=5),
)
def test_time(value: float, precision: int) -> None:
    assert UnitConverter()(
        "time", value, source_unit="second", target_unit="second", precision=precision
    ) == round(value, precision)
    assert UnitConverter()(
        "time", value, source_unit="min", target_unit="min", precision=precision
    ) == round(value, precision)
    assert UnitConverter()(
        "time", value, source_unit="h", target_unit="h", precision=precision
    ) == round(value, precision)
    assert UnitConverter()(
        "time", value, source_unit="h", target_unit="sec", precision=precision
    ) == round(value * 3600, precision)
    assert UnitConverter()(
        "time", value, source_unit="min", target_unit="sec", precision=precision
    ) == round(value * 60, precision)


@given(
    floats(min_value=0, max_value=1_000_000, allow_nan=False, allow_infinity=False),
    integers(min_value=1, max_value=5),
)
def test_mass(value: float, precision: int) -> None:
    assert UnitConverter()(
        "mass", value, source_unit="gram", target_unit="gram", precision=precision
    ) == round(value, precision)
    assert UnitConverter()(
        "mass", value, source_unit="kilogram", target_unit="kilogram", precision=precision
    ) == round(value, precision)
    assert UnitConverter()(
        "mass", value, source_unit="gram", target_unit="kilogram", precision=precision
    ) == round(value/1000, precision)
    assert UnitConverter()(
        "mass", value, source_unit="kilogram", target_unit="gram", precision=precision
    ) == round(value * 1000, precision)
    assert UnitConverter()(
        "mass", value, source_unit="g", target_unit="kg", precision=precision
    ) == round(value/1000, precision)


@given(
    floats(min_value=0, max_value=1_000_000, allow_nan=False, allow_infinity=False),
    integers(min_value=1, max_value=5),
)
def test_pressure(value: float, precision: int) -> None:
    # mbar to Pa
    assert UnitConverter()(
        "pressure", value, source_unit="mbar", target_unit="Pa", precision=precision
    ) == round(value * 100, precision)
    # mbar to mmHg
    assert UnitConverter()(
        "pressure", value, source_unit="mmHg", target_unit="Pa", precision=precision
    ) == round(value * mmHg, precision)
    # torr to Pa
    assert UnitConverter()(
        "pressure", value, source_unit="torr", target_unit="Pa", precision=precision
    ) == round(value * torr, precision)
    # mbar to mmHg
    assert UnitConverter()(
        "pressure", value, source_unit="mbar", target_unit="mmHg", precision=precision
    ) == round(value / mmHg * (1e-3 * bar), precision)
    # torr to mbar
    assert UnitConverter()(
        "pressure", value, source_unit="torr", target_unit="mbar", precision=precision
    ) == round(value * torr / (1e-3 * bar), precision)


@given(floats(allow_nan=False), integers(min_value=1, max_value=5))
def test_no_change(value: float, precision: int) -> None:
    assert UnitConverter()(
        "float", value, source_unit="None", target_unit="None", precision=precision
    ) == round(value, precision)
