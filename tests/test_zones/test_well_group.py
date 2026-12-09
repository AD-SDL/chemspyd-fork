import pytest
from decimal import Decimal
from hypothesis import given
from hypothesis.strategies import floats

from chemspyd.zones.chemspeed_well import Well
from chemspyd.zones.well_group import WellGroup
from chemspyd.exceptions import ChemspydQuantityError

from ..constants import PRECISION
from ..strategies import wells


@given(wells(track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True))
def test_init_single_well(well: Well):
    well_group = WellGroup(well, {"Well1": well})
    assert len(well_group.well_list) == 1
    assert well_group.well_list[0] == well


@given(
    wells(track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True),
    wells(track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True)
)
def test_init_list_of_wells(well_1: Well, well_2: Well):
    wells = [well_1, well_2]
    well_group = WellGroup(wells, {"Well1": well_1, "Well2": well_2})
    assert len(well_group.well_list) == 2
    assert well_group.well_list == wells


@given(wells(name="Well1", track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True))
def test_init_single_well_name(well: Well):
    well_group = WellGroup("Well1", {"Well1": (well, "default")})
    assert len(well_group.well_list) == 1
    assert isinstance(well_group.well_list[0], Well)
    assert well_group.well_list[0].element.name == "Well1"


@given(
    wells(name="Well1", track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True),
    wells(name="Well2", track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True),
)
def test_init_list_of_well_names(well_1: Well, well_2: Well):
    well_group = WellGroup(["Well1", "Well2"], {"Well1": (well_1, "default"), "Well2": (well_2, "default")})
    assert len(well_group.well_list) == 2
    assert isinstance(well_group.well_list[0], Well)
    assert well_group.well_list[0].element.name == "Well1"
    assert isinstance(well_group.well_list[1], Well)
    assert well_group.well_list[1].element.name == "Well2"


@given(
    wells(name="Well1", track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True),
    wells(name="Well2", track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True),
)
def test_set_state(well_1: Well, well_2: Well):

    well_1.element.states = {"default": "Well1", "state": "Well1"}
    well_2.element.states = {"default": "Well1", "state": "Well1"}

    well_group = WellGroup([well_1, well_2], {"Well1": (well_1, "default"), "Well2": (well_2, "default")})
    well_group.set_state("state")
    assert well_group.well_list[0].state == "state"
    assert well_group.well_list[1].state == "state"


@pytest.mark.xfail(raises=NotImplementedError)
def test_set_parameter():
    raise NotImplementedError()


@given(
    wells(name="Well1", track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True),
    wells(name="Well2", track_quantities=True, min_volume=0, max_volume=1000, addable_liquid=True),
    floats(min_value=1.0, max_value=10.0),
)
def test_add_liquid(well_1: Well, well_2: Well, amount: float):

    amount = round(amount, 3)

    expected_amount_1 = amount + well_1.element.default_quantity
    expected_amount_2 = amount + well_2.element.default_quantity

    well_group = WellGroup([well_1, well_2], {"Well1": (well_1, "default"), "Well2": (well_2, "default")})

    if (expected_amount_1 > well_1.element.max_volume) or (expected_amount_2 > well_2.element.max_volume):
        with pytest.raises(ChemspydQuantityError):
            well_group.add_liquid(amount)
    else:

        well_group.add_liquid(amount)
        assert round(float(well_group.well_list[0]._quantity), 2) == pytest.approx(round(expected_amount_1, 2), abs=0.02)
        assert round(float(well_group.well_list[1]._quantity), 2) == pytest.approx(round(expected_amount_2, 2), abs=0.02)


@given(
    wells(name="Well1", track_quantities=True, min_volume=0, max_volume=1000, removable_liquid=True),
    wells(name="Well2", track_quantities=True, min_volume=0, max_volume=1000, removable_liquid=True),
    floats(min_value=1.0, max_value=10.0, width=16, allow_infinity=False, allow_nan=False),
)
def test_remove_liquid(well_1: Well, well_2: Well, amount: float):

    amount = round(amount, 3)

    expected_amount_1 = float(well_1.quantity) - amount
    expected_amount_2 = float(well_2.quantity) - amount

    well_group = WellGroup([well_1, well_2], {"Well1": (well_1, "default"), "Well2": (well_2, "default")})

    if (expected_amount_1 < well_1.min_volume) or (expected_amount_2 < well_2.min_volume):
        with pytest.raises(ChemspydQuantityError):
            well_group.remove_liquid(amount)
    else:
        well_group.remove_liquid(amount)
        assert round(float(well_group.well_list[0]._quantity), 2) == pytest.approx(round(expected_amount_1, 2), abs=0.02)
        assert round(float(well_group.well_list[1]._quantity), 2) == pytest.approx(round(expected_amount_2, 2), abs=0.02)


@given(
    wells(name="Well1", track_quantities=True, min_volume=0, max_volume=1000, addable_solid=True),
    wells(name="Well2", track_quantities=True, min_volume=0, max_volume=1000, addable_solid=True),
    floats(min_value=1.0, max_value=10.0, width=16, allow_infinity=False, allow_nan=False),
)
def test_add_solid(well_1: Well, well_2: Well, amount: float):

    amount = round(amount, 3)

    expected_amount_1 = float(well_1.quantity)  # NOTE: doesn't change!!!
    expected_amount_2 = float(well_2.quantity)  # NOTE: doesn't change!!!

    well_group = WellGroup([well_1, well_2], {"Well1": (well_1, "default"), "Well2": (well_2, "default")})

    if (expected_amount_1 > well_1.element.max_volume) or (expected_amount_2 > well_2.element.max_volume):
        with pytest.raises(ChemspydQuantityError):
            well_group.add_solid(amount)
    else:

        well_group.add_solid(amount)
        assert round(float(well_group.well_list[0]._quantity), 2) == pytest.approx(round(expected_amount_1, 2), abs=0.02)
        assert round(float(well_group.well_list[1]._quantity), 2) == pytest.approx(round(expected_amount_2, 2), abs=0.02)


@given(
    wells(name="Well1", track_quantities=True, min_volume=1, max_volume=1000, removable_solid=True, removable_liquid=True),
    wells(name="Well2", track_quantities=True, min_volume=1, max_volume=1000, removable_solid=True, removable_liquid=True),
    floats(min_value=1.0, max_value=10.0, width=16, allow_infinity=False, allow_nan=False),
)
def test_remove_solid(well_1: Well, well_2: Well, amount: float):

    expected_amount_1 = float((well_1._quantity - Decimal(amount).quantize(PRECISION)))  # type: ignore
    expected_amount_2 = float((well_2._quantity - Decimal(amount).quantize(PRECISION)))  # type: ignore

    well_group = WellGroup([well_1, well_2], {"Well1": (well_1, "default"), "Well2": (well_2, "default")})

    if (expected_amount_1 < 0) or (expected_amount_2 < 0):
        with pytest.raises(ChemspydQuantityError):
            well_group.remove_solid(amount)
    else:
        well_group.remove_solid(amount)
        assert round(float(well_group.well_list[0]._quantity), 2) == pytest.approx(round(expected_amount_1, 2), abs=0.02)
        assert round(float(well_group.well_list[1]._quantity), 2) == pytest.approx(round(expected_amount_2, 2), abs=0.02)


@given(
    wells(name="Well1", track_quantities=True, min_volume=1, max_volume=1000, removable_solid=True, removable_liquid=True),
    wells(name="Well2", track_quantities=True, min_volume=1, max_volume=1000, removable_solid=True, removable_liquid=True),
)
def test_str(well_1: Well, well_2: Well):
    well_group = WellGroup([well_1, well_2], {"Well1": (well_1, "default"), "Well2": (well_2, "default")})
    assert str(well_group) == ";".join([str(well_1), str(well_2)])


@given(
    wells(name="Well1", track_quantities=True, min_volume=1, max_volume=1000, removable_solid=True, removable_liquid=True),
    wells(name="Well2", track_quantities=True, min_volume=1, max_volume=1000, removable_solid=True, removable_liquid=True),
)
def test_get_element_string(well_1: Well, well_2: Well):
    well_group = WellGroup([well_1, well_2], {"Well1": (well_1, "default"), "Well2": (well_2, "default")})
    assert (well_group.get_element_string() == "Well1;Well2" or well_group.get_element_string() == "Well2;Well1")
