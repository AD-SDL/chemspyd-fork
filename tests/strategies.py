from typing import Tuple, Optional, Dict

from hypothesis import assume
from hypothesis.strategies import (
    booleans,
    composite,
    decimals,
    floats,
    integers,
    text,
    tuples,
)

from chemspyd.utils import Vial, WellUnion
from chemspyd.zones import ChemspeedElement, Well


@composite
def vial_volumes(
    draw, min_volume: float, max_volume: float
) -> Tuple[float, float, float]:
    """
    Generates min, max, and current volume values for a vial
    """
    min_vol = draw(decimals(min_value=min_volume, max_value=max_volume, places=3))
    max_vol = draw(decimals(min_value=float(min_vol), max_value=max_volume, places=3))
    curr_vol = draw(
        decimals(min_value=float(min_vol), max_value=float(max_vol), places=3)
    )
    assume(max_vol > curr_vol > min_vol)
    return float(min_vol), float(max_vol), float(curr_vol)


@composite
def vials(draw, min_volume: float, max_volume: float) -> Vial:
    """
    Generates vial with min, max, and current value in the given range
    """
    vols = draw(vial_volumes(min_volume=min_volume, max_volume=max_volume))
    vial: Vial = Vial(*vols)
    return vial


@composite
def wellunions(
    draw,
    min_value: int,
    max_value: int,
    min_volume: float,
    max_volume: float,
    randomize: bool = False,
) -> WellUnion:
    num_wells = draw(integers(min_value=min_value, max_value=max_value))
    min_vol, max_vol, curr_vol = draw(
        vial_volumes(min_volume=min_volume, max_volume=max_volume)
    )
    well_names = [f"W{i+1}" for i in range(num_wells)]
    wells = WellUnion(
        well_names,
        min_volume=min_vol,
        max_volume=max_vol,
        init_volume=curr_vol,
        randomize=randomize,
    )
    return wells


@composite
def element_props(
    draw,
    name: Optional[str] = None,
    no_wells: Optional[int] = None,
    max_volume: Optional[float] = None,
    default_quantity: Optional[float] = None,
    addable_liquid: Optional[bool] = None,
    removable_liquid: Optional[bool] = None,
    addable_solid: Optional[bool] = None,
    removable_solid: Optional[bool] = None,
    thermostat: Optional[bool] = None,
    stir: Optional[bool] = None,
    reflux: Optional[bool] = None,
    vacuum_pump: Optional[bool] = None,
    drawer: Optional[bool] = None,
    environment: Optional[bool] = None,
    multi_state: bool = False,
) -> dict:
    _name = draw(text(min_size=1)) if name is None else name
    _no_wells = (
        draw(integers(min_value=1, max_value=100)) if no_wells is None else no_wells
    )
    _max_volume = (
        draw(floats(min_value=0, max_value=1000, exclude_min=True))
        if max_volume is None
        else max_volume
    )
    _default_quantity = (
        draw(floats(min_value=0, max_value=max_volume, exclude_min=True))
        if default_quantity is None
        else default_quantity
    )
    _addable_liquid = draw(booleans()) if addable_liquid is None else addable_liquid
    _removable_liquid = (
        draw(booleans()) if removable_liquid is None else removable_liquid
    )
    _addable_solid = draw(booleans()) if addable_solid is None else addable_solid
    _removable_solid = draw(booleans()) if removable_solid is None else removable_solid
    _thermostat = (
        (["on", "off"] if draw(booleans()) else None)
        if thermostat is None
        else (["on", "off"] if thermostat else None)
    )
    _stir = (
        (["on", "off"] if draw(booleans()) else None)
        if stir is None
        else (["on", "off"] if stir else None)
    )
    _reflux = (
        (["on", "off"] if draw(booleans()) else None)
        if reflux is None
        else (["on", "off"] if reflux else None)
    )
    _vacuum_pump = (
        (["on", "off"] if draw(booleans()) else None)
        if vacuum_pump is None
        else (["on", "off"] if vacuum_pump else None)
    )
    _drawer = (
        (["open", "close"] if draw(booleans()) else None)
        if drawer is None
        else (["on", "off"] if drawer else None)
    )
    _environment = (
        (["none", "vacuum", "inert"] if draw(booleans()) else None)
        if environment is None
        else (["none", "vacuum", "inert"] if environment else None)
    )
    _states = {"default": _name}
    if multi_state:
        for _ in range(draw(integers(min_value=1, max_value=5))):
            _states[draw(text(min_size=1, max_size=49))] = draw(text(min_size=1))

    props = {
        "no_wells": _no_wells,
        "max_volume": _max_volume,
        "default_quantity": _default_quantity,
        "addable_liquid": _addable_liquid,
        "removable_liquid": _removable_liquid,
        "addable_solid": _addable_solid,
        "removable_solid": _removable_solid,
        "thermostat": _thermostat,
        "stir": _stir,
        "reflux": _reflux,
        "vacuum_pump": _vacuum_pump,
        "drawer": _drawer,
        "environment": _environment,
        "states": _states,
    }
    if _thermostat is not None:
        props["thermostat_ramp"] = (tuples(integers(), integers())).map(list)

    if _stir is not None:
        props["stir_rate"] = (tuples(integers(), integers())).map(list)

    if _reflux is not None:
        props["reflux_temperature"] = (tuples(integers(), integers())).map(list)

    if _vacuum_pump is not None:
        props["vacuum_pump_pressure"] = (tuples(integers(), integers())).map(list)

    return props


@composite
def element_configs(draw, num: int) -> Dict[str, dict]:
    elements = {}
    for _ in range(num):
        name = draw(text(min_size=1, max_size=10))
        elements[name] = draw(element_props())

    return elements


@composite
def elements(
    draw,
    name: Optional[str] = None,
    no_wells: Optional[int] = None,
    max_volume: Optional[float] = None,
    default_quantity: Optional[float] = None,
    addable_liquid: Optional[bool] = None,
    removable_liquid: Optional[bool] = None,
    addable_solid: Optional[bool] = None,
    removable_solid: Optional[bool] = None,
    thermostat: Optional[bool] = None,
    stir: Optional[bool] = None,
    reflux: Optional[bool] = None,
    vacuum_pump: Optional[bool] = None,
    drawer: Optional[bool] = None,
    environment: Optional[bool] = None,
    multi_state: bool = False,
) -> ChemspeedElement:
    _name = draw(text(min_size=1)) if name is None else name
    _no_wells = (
        draw(integers(min_value=1, max_value=100)) if no_wells is None else no_wells
    )
    _max_volume = (
        draw(floats(min_value=0, max_value=1000, exclude_min=True))
        if max_volume is None
        else max_volume
    )
    _default_quantity = (
        draw(floats(min_value=0, max_value=_max_volume, exclude_min=True))
        if default_quantity is None
        else default_quantity
    )
    _addable_liquid = draw(booleans()) if addable_liquid is None else addable_liquid
    _removable_liquid = (
        draw(booleans()) if removable_liquid is None else removable_liquid
    )
    _addable_solid = draw(booleans()) if addable_solid is None else addable_solid
    _removable_solid = draw(booleans()) if removable_solid is None else removable_solid
    _thermostat = (
        (["on", "off"] if draw(booleans()) else None)
        if thermostat is None
        else (["on", "off"] if thermostat else None)
    )
    _stir = (
        (["on", "off"] if draw(booleans()) else None)
        if stir is None
        else (["on", "off"] if stir else None)
    )
    _reflux = (
        (["on", "off"] if draw(booleans()) else None)
        if reflux is None
        else (["on", "off"] if reflux else None)
    )
    _vacuum_pump = (
        (["on", "off"] if draw(booleans()) else None)
        if vacuum_pump is None
        else (["on", "off"] if vacuum_pump else None)
    )
    _drawer = (
        (["open", "close"] if draw(booleans()) else None)
        if drawer is None
        else (["on", "off"] if drawer else None)
    )
    _environment = (
        (["none", "vacuum", "inert"] if draw(booleans()) else None)
        if environment is None
        else (["none", "vacuum", "inert"] if environment else None)
    )
    _states = {"default": _name}
    if multi_state:
        for _ in range(draw(integers(min_value=1, max_value=5))):
            _states[draw(text(min_size=1, max_size=49))] = draw(text(min_size=1))

    props = {
        "no_wells": _no_wells,
        "max_volume": _max_volume,
        "default_quantity": _default_quantity,
        "addable_liquid": _addable_liquid,
        "removable_liquid": _removable_liquid,
        "addable_solid": _addable_solid,
        "removable_solid": _removable_solid,
        "thermostat": _thermostat,
        "stir": _stir,
        "reflux": _reflux,
        "vacuum_pump": _vacuum_pump,
        "drawer": _drawer,
        "environment": _environment,
        "states": _states,
    }
    if _thermostat is not None:
        props["thermostat_ramp"] = (tuples(integers(), integers())).map(list)

    if _stir is not None:
        props["stir_rate"] = (tuples(integers(), integers())).map(list)

    if _reflux is not None:
        props["reflux_temperature"] = (tuples(integers(), integers())).map(list)

    if _vacuum_pump is not None:
        props["vacuum_pump_pressure"] = (tuples(integers(), integers())).map(list)

    element = ChemspeedElement(name=_name, properties=props)
    return element


@composite
def wells(
    draw,
    track_quantities: bool = False,
    min_volume: Optional[float] = None,
    name: Optional[str] = None,
    no_wells: Optional[int] = None,
    max_volume: Optional[float] = None,
    default_quantity: Optional[float] = None,
    addable_liquid: Optional[bool] = None,
    removable_liquid: Optional[bool] = None,
    addable_solid: Optional[bool] = None,
    removable_solid: Optional[bool] = None,
    thermostat: Optional[bool] = None,
    stir: Optional[bool] = None,
    reflux: Optional[bool] = None,
    vacuum_pump: Optional[bool] = None,
    drawer: Optional[bool] = None,
    environment: Optional[bool] = None,
    multi_state: bool = True,
) -> Well:
    e = draw(
        elements(
            name=name,
            no_wells=no_wells,
            max_volume=max_volume,
            default_quantity=default_quantity,
            addable_liquid=addable_liquid,
            removable_liquid=removable_liquid,
            addable_solid=addable_solid,
            removable_solid=removable_solid,
            thermostat=thermostat,
            stir=stir,
            reflux=reflux,
            vacuum_pump=vacuum_pump,
            drawer=drawer,
            environment=environment,
            multi_state=multi_state,
        )
    )
    i = draw(integers(min_value=0, max_value=100))
    min_v = (
        draw(floats(min_value=0, max_value=100, exclude_min=True))
        if min_volume is None
        else min_volume
    )
    w = Well(element=e, index=i, track_quantities=track_quantities, min_volume=min_v)
    return w
