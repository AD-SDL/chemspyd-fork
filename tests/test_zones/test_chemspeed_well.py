import random
from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis.strategies import floats, text

from chemspyd.exceptions import ChemspydElementError, ChemspydQuantityError
from chemspyd.zones import Well
from ..constants import PRECISION
from ..strategies import wells, elements


@given(elements())
def test_well_init_track_quantities_without_min_volume_raises_value_error(chemspeed_element):
    with pytest.raises(ValueError, match="Expected 'min_volume' to be a float when track_quantities is set to True. Received: None"):
        Well(chemspeed_element, 1, True, logger=None)


@given(wells())
def test_str(w: Well):
    assert w.__str__() == f"{w.element.states[w._state]}:{w.index}"
    assert str(w) == f"{w.element.states[w._state]}:{w.index}"


@given(wells(), text(min_size=50))
def test_call(w: Well, state: str):
    states = w.element.states
    current_state = w.state
    new_state = random.choice([s for s in states if s != current_state])

    with pytest.raises(ChemspydElementError):
        w(state)

    w(new_state)
    assert w.state == new_state


@given(wells(), wells())
def test_well_eq(well_1: Well, well_2: Well):
    assert well_1 == well_1
    assert well_2 == well_2

    if (well_1.element == well_2.element) and (well_1.index == well_2.index):
        assert (well_1 == well_2)
    else:
        assert (well_1 == well_2) is False


@given(wells(), text(min_size=50))
def test_well_state(w: Well, state: str):
    states = w.element.states
    current_state = w.state
    new_state = random.choice([s for s in states if s != current_state])

    with pytest.raises(ChemspydElementError):
        w(state)

    w.state = new_state
    assert w.state == new_state


@given(wells(), text(min_size=50))
def test_well_state_raises_chemspyd_element_error(w: Well, state: str):
    with pytest.raises(ChemspydElementError):
        w.state = state


@given(wells(track_quantities=True))
def test_quantity(w: Well):
    assert w.quantity == Decimal(w.element.default_quantity).quantize(PRECISION)


@given(wells(addable_liquid=True), wells(addable_liquid=False, removable_liquid=False))
def test_well_min_volume(well_1: Well, well_2: Well):
    well_1.min_volume = 5
    assert well_1.min_volume == 5

    with pytest.raises(ChemspydElementError):
        well_2.min_volume = 5


@given(wells(addable_liquid=True, removable_liquid=True))
def test_well_removable_volume(w: Well):
    w.quantity = 8
    w.min_volume = 2
    assert w.removable_volume == 6


@given(wells(addable_liquid=True, removable_liquid=True))
def test_well_addable_volume(w: Well):
    w.quantity = 3
    w.min_volume = 2
    w.element.max_volume = 10
    assert w.addable_volume == 7


@given(wells(addable_liquid=True, removable_liquid=True))
def test_well_volume_available_true(w: Well):
    w.element.max_volume = 10
    w.quantity = 5
    w.min_volume = 2
    assert w.volume_available(3) is True


@given(wells(addable_liquid=True, removable_liquid=True))
def test_well_volume_available_false(w: Well):
    w.element.max_volume = 10
    w.quantity = 5
    w.min_volume = 2
    assert w.volume_available(10) is False


@given(
    wells(track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True),
    floats(min_value=0, max_value=1000),
)
def test_add_liquid(w: Well, quantity: float):
    initial_volume = float(w.quantity)

    if Decimal(quantity + initial_volume).quantize(PRECISION) > w.element.max_volume:
        with pytest.raises(ChemspydQuantityError):
            w.add_liquid(quantity=quantity)
    else:
        w.add_liquid(quantity=quantity)
        assert w.quantity == Decimal(initial_volume + quantity).quantize(PRECISION)


@given(
    wells(
        track_quantities=True,
        addable_liquid=True,
        removable_liquid=True,
        min_volume=0,
        max_volume=1000,
    ),
    floats(min_value=0, max_value=1000),
)
def test_remove_liquid(w: Well, quantity: float):
    initial_volume = float(w.quantity)

    if Decimal(initial_volume - quantity).quantize(PRECISION) < w.min_volume:
        with pytest.raises(ChemspydQuantityError):
            w.remove_liquid(quantity=quantity)
    else:
        w.remove_liquid(quantity=quantity)
        assert w.quantity == Decimal(initial_volume - quantity).quantize(PRECISION)


@given(
    wells(track_quantities=True, min_volume=0, max_volume=1000, addable_solid=False),
    floats(min_value=0, max_value=1000),
)
def test_add_solid(w: Well, quantity: float):
    with pytest.raises(ChemspydElementError):
        w.add_solid(quantity=quantity)

    w.element.addable_solid = True
    w.add_solid(quantity=quantity)


@given(
    wells(track_quantities=True, min_volume=0, max_volume=1000, removable_solid=False),
    floats(min_value=0, max_value=1000),
)
def test_remove_solid(w: Well, quantity: float):
    with pytest.raises(ChemspydElementError):
        w.remove_solid(quantity=quantity)

    w.element.removable_solid = True
    if float(w.quantity - Decimal(quantity).quantize(PRECISION)) < 0:
        with pytest.raises(ChemspydQuantityError):
            w.remove_solid(quantity=quantity)
    else:
        initial_amount = float(w.quantity)
        w.remove_solid(quantity=quantity)
        assert w.quantity == Decimal(initial_amount - quantity).quantize(PRECISION)


@given(wells())
def test_get_element_string(w: Well):
    assert w.get_element_string() == w.element.states[w._state]
