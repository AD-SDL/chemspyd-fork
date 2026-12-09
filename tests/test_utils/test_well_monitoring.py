from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis.strategies import floats

from chemspyd.utils import Vial, WellUnion, UnavailableError
from ..constants import PRECISION
from ..strategies import vials, wellunions


@given(vials(min_volume=0, max_volume=100))
def test_usable_volume(vial: Vial):
    assert vial.usable_volume == Decimal(
        vial.current_volume - vial.min_volume
    ).quantize(PRECISION)


@given(vials(min_volume=0, max_volume=100))
def test_capacity(vial: Vial):
    assert vial.capacity == (vial.max_volume - vial.current_volume)


@given(vials(min_volume=0, max_volume=100), floats(min_value=0, max_value=100))
def test_available(vial: Vial, volume_to_add: float):
    assert vial.available(volume_to_check=volume_to_add) == (
        (vial.min_volume - vial.current_volume)
        <= Decimal(volume_to_add).quantize(PRECISION)
        <= vial.capacity
    )


@given(vials(min_volume=0, max_volume=1000), floats(min_value=0, max_value=1000))
def test_add(vial: Vial, volume_to_add: float):
    init_vol = float(vial.current_volume)
    vial.add(volume_added=volume_to_add)
    assert vial.current_volume == Decimal(volume_to_add + init_vol).quantize(PRECISION)


@given(vials(min_volume=0, max_volume=1000), floats(min_value=0, max_value=1000))
def test_remove(vial: Vial, volume_to_remove: float):
    init_vol = float(vial.current_volume)
    vial.remove(volume_removed=volume_to_remove)
    assert vial.current_volume == Decimal(init_vol - volume_to_remove).quantize(
        PRECISION
    )


@given(wellunions(min_value=1, max_value=100, min_volume=0, max_volume=1000))
def test_total_capacity(wells: WellUnion):
    total = Decimal(0).quantize(PRECISION)
    for v in wells.vials.values():
        total += v.capacity
    assert wells.total_capacity == total


@given(wellunions(min_value=1, max_value=100, min_volume=0, max_volume=1000))
def test_total_usable(wells: WellUnion):
    total = Decimal(0).quantize(PRECISION)
    for v in wells.vials.values():
        total += v.usable_volume
    assert wells.total_usable == total


@given(
    wellunions(min_value=1, max_value=100, min_volume=0, max_volume=1000),
    floats(min_value=1, max_value=1000, exclude_min=True),
)
def test_possible_transfers(wells: WellUnion, volume: float):
    total = Decimal(0).quantize(PRECISION)
    for v in wells.vials.values():
        total += v.usable_volume // Decimal(volume).quantize(PRECISION)
    assert wells.possible_transfers(volume) == total


@given(
    wellunions(min_value=1, max_value=100, min_volume=0, max_volume=1000),
    floats(min_value=1, max_value=1000, exclude_min=True),
)
def test_get_available_wells(wells: WellUnion, volume: float):
    available_wells = []
    for w_name, w_obj in wells.vials.items():
        if w_obj.available(volume):
            available_wells.append(w_name)
    assert wells.get_available_vials(volume) == available_wells


@given(
    wellunions(
        min_value=1, max_value=100, min_volume=0, max_volume=1000, randomize=True
    ),
    floats(min_value=1, max_value=1000, exclude_min=True),
)
def test_get_vial(wells: WellUnion, volume: float):
    current_vols = {}

    for w_name, w_obj in wells.vials.items():
        if w_obj.available(volume):
            current_vols[w_name] = w_obj.current_volume

    if len(current_vols) < 1:
        with pytest.raises(UnavailableError):
            wells.get_vial(volume=volume)
    else:
        wells.get_vial(volume=volume)
        num_changed = 0

        for w_name, w_obj in wells.vials.items():
            old_volume = current_vols[w_name]
            new_volume = w_obj.current_volume
            if (new_volume - old_volume) == Decimal(volume).quantize(PRECISION):
                num_changed += 1

        if len(current_vols) > 0:
            assert num_changed == 1
        else:
            assert num_changed == 0


@given(wellunions(min_value=1, max_value=100, min_volume=0, max_volume=1000))
def test_get_max_capacity(wells: WellUnion):
    well, capacity = wells.get_max_capacity()

    maximum, vial = 0, None
    for vial_name, vial_obj in wells.vials.items():
        if vial_obj.capacity > maximum:
            vial = vial_name
            maximum = vial_obj.capacity

    assert (maximum == capacity) and (vial == well)
