import pytest
from hypothesis import given

from chemspyd.zones import ChemspeedElement as CE
from chemspyd.exceptions import ChemspydPropertyError

from ..strategies import elements, element_props


@given(element_props())
def test_chemspeed_element_init(properties: dict):

    chemspeed_element = CE("Element1", properties)
    assert chemspeed_element.name == "Element1"
    assert chemspeed_element.no_wells == properties["no_wells"]
    assert chemspeed_element.max_volume == properties["max_volume"]
    assert chemspeed_element.default_quantity == properties["default_quantity"]
    assert chemspeed_element.addable_liquid is properties["addable_liquid"]
    assert chemspeed_element.removable_liquid is properties["removable_liquid"]
    assert chemspeed_element.addable_solid is properties["addable_solid"]
    assert chemspeed_element.removable_solid is properties["removable_solid"]
    assert chemspeed_element.thermostat == properties["thermostat"]
    assert chemspeed_element.stir == properties["stir"]
    assert chemspeed_element.reflux == properties["reflux"]
    assert chemspeed_element.vacuum_pump == properties["vacuum_pump"]
    assert chemspeed_element.drawer == properties["drawer"]
    assert chemspeed_element.environment == properties["environment"]
    assert chemspeed_element.states == properties["states"]


@given(element_props())
def test_chemspeed_element_init_missing_keys(properties: dict):

    removed_key, removed_values = properties.popitem()

    if not CE._required_keys.issubset(properties):
        with pytest.raises(
            ChemspydPropertyError,
            match=f"Configuration of Element1 failed. Missing keys {{'{removed_key}'}} for element Element1."
        ):
            CE("Element1", properties)


@given(elements())
def test_str(e: CE):
    assert e.__str__() == e.name
    assert str(e) == e.name


@given(elements())
def test_chemspeed_element_eq(e: CE):
    assert e == e
