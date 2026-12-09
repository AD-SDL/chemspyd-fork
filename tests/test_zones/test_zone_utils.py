from chemspyd.zones import initialize_zones

from hypothesis import given

from ..strategies import element_configs


@given(element_configs(num=10))
def test_initialize_zones(element_configs: dict):
    elements, wells = initialize_zones(
        config=element_configs, track_quantities=False, logger=None
    )

    for element_name, element in elements.items():
        assert element.no_wells == element_configs[element_name]["no_wells"]
        assert element.max_volume == element_configs[element_name]["max_volume"]
        assert (
            element.default_quantity
            == element_configs[element_name]["default_quantity"]
        )
        assert element.addable_liquid == element_configs[element_name]["addable_liquid"]
        assert (
            element.removable_liquid
            == element_configs[element_name]["removable_liquid"]
        )
        assert element.addable_solid == element_configs[element_name]["addable_solid"]
        assert (
            element.removable_solid == element_configs[element_name]["removable_solid"]
        )
        assert element.thermostat == element_configs[element_name]["thermostat"]
        assert element.stir == element_configs[element_name]["stir"]
        assert element.reflux == element_configs[element_name]["reflux"]
        assert element.vacuum_pump == element_configs[element_name]["vacuum_pump"]
        assert element.drawer == element_configs[element_name]["drawer"]
        assert element.environment == element_configs[element_name]["environment"]
        assert element.states == element_configs[element_name]["states"]


if __name__ == "__main__":
    test_initialize_zones()
