from typing import Tuple, List, Dict, Any

import pytest
from pathlib import Path

from chemspyd import Controller
from chemspyd.zones import WellGroup
from chemspyd.routines import routines as R

from ..utils import autosuite_assertion, kwargs2argline

element_config = Path("configuration/element_config.json")
system_liquids = Path("configuration/system_liquids.json")
statuses = Path("configuration/statuses.json")


@autosuite_assertion
def test_prime_pump(tmpdir: Path) -> Tuple[str, str]:

    controller = Controller(
        cmd_folder=tmpdir,
        element_config=element_config,
        system_liquids=system_liquids,
        statuses=statuses,
        stdout=False,
        logfile=(tmpdir / "log.txt"),
        verbosity=0,
        simulation=False,
        track_quantities=False,
    )

    pump = 1
    volume = 1.0

    R.prime_pumps(chmspd=controller, pump=pump, volume=volume)

    source = str(controller.system_liquids[str(pump)]["liquid_zone"])
    destination = str(controller.system_liquids[str(pump)]["waste_zone"])
    needle = pump
    volume = volume
    src_flow = 20.0
    dst_flow = 40.0
    rinse_volume = 0.0
    src_bu = True
    src_distance = 3.0
    dst_bu = False
    dst_distance = 5.0
    rinse_stn = 1
    airgap = 0.01
    post_airgap = 0.0
    airgap_dst = "WASTE1"
    extra_volume = 0.0
    extra_dst = "WASTE1"
    equib_src = 0.0
    equib_dst = 0.0
    multi_aspiration = False

    source: WellGroup = WellGroup(
        source, well_configuration=controller.wells, logger=controller.logger
    )
    destination: WellGroup = WellGroup(
        destination, well_configuration=controller.wells, logger=controller.logger
    )
    airgap_dst: WellGroup = WellGroup(
        airgap_dst, well_configuration=controller.wells, logger=controller.logger
    )
    extra_dst: WellGroup = WellGroup(
        extra_dst, well_configuration=controller.wells, logger=controller.logger
    )

    expected_kwargs: Dict[str, Dict[str, Any]] = {
        "Source Zone": {"value": str(source), "unit": None},
        "Destination Zone": {"value": str(destination), "unit": None},
        "Volume": {"value": volume, "unit": "mL"},
        "Needle No.": {"value": needle, "unit": None},
        "Flow Rate (Source)": {"value": src_flow, "unit": "mL/min"},
        "Bottom-Up (Source)": {"value": int(src_bu), "unit": None},
        "Distance (Source)": {"value": src_distance, "unit": "mm"},
        "Flow Rate (Destination)": {"value": dst_flow, "unit": "mL/min"},
        "Bottom-Up (Destination)": {"value": int(dst_bu), "unit": None},
        "Distance (Destination)": {"value": dst_distance, "unit": "mm"},
        "Rinse Volume": {"value": rinse_volume, "unit": "mL"},
        "Rinse Station No.": {"value": rinse_stn, "unit": None},
        "Airgap Volume": {"value": airgap, "unit": "mL"},
        "Post-Airgap Volume": {"value": post_airgap, "unit": "mL"},
        "Airgap Destination": {"value": airgap_dst, "unit": None},
        "Extra Volume": {"value": extra_volume, "unit": "mL"},
        "Extra Volume Destination": {"value": extra_dst, "unit": None},
        "Equilib. Time (Source)": {"value": equib_src, "unit": "s"},
        "Equilib. Time (Destination)": {"value": equib_dst, "unit": "s"},
        "Multi. Aspiration Allowed": {
            "value": int(multi_aspiration),
            "unit": None,
        },
    }

    expected_command = "transfer_liquid"
    expected_values = ",".join([str(expected_kwargs[kwarg]["value"]) for kwarg in expected_kwargs]) + ",end"

    return expected_command, expected_values


@autosuite_assertion
def test_inject_to_hplc(tmpdir: Path) -> List[List[str]]:
    controller = Controller(
        cmd_folder=tmpdir,
        element_config=element_config,
        system_liquids=system_liquids,
        statuses=statuses,
        stdout=False,
        logfile=(tmpdir / "log.txt"),
        verbosity=0,
        simulation=False,
        track_quantities=False,
    )

    source = "ISYNTH:1"
    destination = "ISYNTH:2"
    volume = 1.0
    needle = 1
    src_flow = 10.0
    src_bu = True
    src_distance = 3.0
    dst_flow = 0.5
    equib_dst = 30.0
    rinse_volume = 2.0
    rinse_after_valve_switch = True
    dst_bu = True
    dst_distance = 0.0
    airgap = 0.0
    rinse_volume = 0.0
    rinse_stn = 1
    equib_dst = equib_dst
    post_airgap = 0.0
    airgap_dst = "WASTE1"
    extra_volume = 0.0
    extra_dst = "WASTE1"
    equib_src = 0.0
    equib_dst = 0.0
    multi_aspiration = False

    R.inject_to_hplc(
        chmspd=controller,
        source=source,
        destination=destination,
        volume=volume,
        needle=needle,
        src_flow=src_flow,
        src_bu=src_bu,
        src_distance=src_distance,
        dst_flow=dst_flow,
        equib_dst=equib_dst,
        rinse_volume=rinse_volume,
        rinse_after_valve_switch=rinse_after_valve_switch
    )

    source: WellGroup = WellGroup(
        source, well_configuration=controller.wells, logger=controller.logger
    )
    destination: WellGroup = WellGroup(
        destination, well_configuration=controller.wells, logger=controller.logger
    )
    airgap_dst: WellGroup = WellGroup(
        airgap_dst, well_configuration=controller.wells, logger=controller.logger
    )
    extra_dst: WellGroup = WellGroup(
        extra_dst, well_configuration=controller.wells, logger=controller.logger
    )

    expected_kwargs: Dict[str, Dict[str, Any]] = {
        "Source Zone": {"value": str(source), "unit": None},
        "Destination Zone": {"value": str(destination), "unit": None},
        "Volume": {"value": volume, "unit": "mL"},
        "Needle No.": {"value": needle, "unit": None},
        "Flow Rate (Source)": {"value": src_flow, "unit": "mL/min"},
        "Bottom-Up (Source)": {"value": int(src_bu), "unit": None},
        "Distance (Source)": {"value": src_distance, "unit": "mm"},
        "Flow Rate (Destination)": {"value": dst_flow, "unit": "mL/min"},
        "Bottom-Up (Destination)": {"value": int(dst_bu), "unit": None},
        "Distance (Destination)": {"value": dst_distance, "unit": "mm"},
        "Rinse Volume": {"value": rinse_volume, "unit": "mL"},
        "Rinse Station No.": {"value": rinse_stn, "unit": None},
        "Airgap Volume": {"value": airgap, "unit": "mL"},
        "Post-Airgap Volume": {"value": post_airgap, "unit": "mL"},
        "Airgap Destination": {"value": airgap_dst, "unit": None},
        "Extra Volume": {"value": extra_volume, "unit": "mL"},
        "Extra Volume Destination": {"value": extra_dst, "unit": None},
        "Equilib. Time (Source)": {"value": equib_src, "unit": "s"},
        "Equilib. Time (Destination)": {"value": equib_dst, "unit": "s"},
        "Multi. Aspiration Allowed": {
            "value": int(multi_aspiration),
            "unit": None,
        },
    }

    expected_command = []
    expected_values = []

    expected_command.append("transfer_liquid")
    expected_values.append(",".join([str(expected_kwargs[kwarg]["value"]) for kwarg in expected_kwargs]) + ",end")

    if rinse_after_valve_switch:
        source_2 = str(controller.system_liquids[str(needle)][
            "liquid_zone"
        ])
        destination_2 = str(controller.system_liquids[str(needle)]["waste_zone"])
        src_flow_2 = 20.0
        dst_flow_2 = 40.0
        dst_bu_2 = False
        dst_distance_2 = 5.0
        airgap_2 = 0.01
        expected_kwargs_2: Dict[str, Dict[str, Any]] = {
            "Source Zone": {"value": str(source_2), "unit": None},
            "Destination Zone": {"value": str(destination_2), "unit": None},
            "Volume": {"value": rinse_volume, "unit": "mL"},
            "Needle No.": {"value": needle, "unit": None},
            "Flow Rate (Source)": {"value": src_flow_2, "unit": "mL/min"},
            "Bottom-Up (Source)": {"value": int(src_bu), "unit": None},
            "Distance (Source)": {"value": src_distance, "unit": "mm"},
            "Flow Rate (Destination)": {"value": dst_flow_2, "unit": "mL/min"},
            "Bottom-Up (Destination)": {"value": int(dst_bu_2), "unit": None},
            "Distance (Destination)": {"value": dst_distance_2, "unit": "mm"},
            "Rinse Volume": {"value": rinse_volume, "unit": "mL"},
            "Rinse Station No.": {"value": rinse_stn, "unit": None},
            "Airgap Volume": {"value": airgap_2, "unit": "mL"},
            "Post-Airgap Volume": {"value": post_airgap, "unit": "mL"},
            "Airgap Destination": {"value": airgap_dst, "unit": None},
            "Extra Volume": {"value": extra_volume, "unit": "mL"},
            "Extra Volume Destination": {"value": extra_dst, "unit": None},
            "Equilib. Time (Source)": {"value": equib_src, "unit": "s"},
            "Equilib. Time (Destination)": {"value": equib_dst, "unit": "s"},
            "Multi. Aspiration Allowed": {
                "value": int(multi_aspiration),
                "unit": None,
            },
        }

        expected_command.append("transfer_liquid")
        expected_values.append(",".join([str(expected_kwargs_2[kwarg]["value"]) for kwarg in expected_kwargs_2]) + ",end")

    return [expected_command, expected_values]


@pytest.mark.timeout(120.0)
@autosuite_assertion
def test_do_schlenk_cycles(tmpdir: Path) -> List[List[str]]:

    controller = Controller(
        cmd_folder=tmpdir,
        element_config=element_config,
        system_liquids=system_liquids,
        statuses=statuses,
        stdout=False,
        logfile=(tmpdir / "log.txt"),
        verbosity=0,
        simulation=False,
        track_quantities=False,
    )

    source = "ISYNTH:1"
    num_cycles = 5
    evac_time = 1
    backfill_time = 1
    vacuum_pressure = 1.5

    R.do_schlenk_cycles(
        chmspd=controller,
        wells=source,
        evac_time=evac_time,
        backfill_time=backfill_time,
        vacuum_pressure=vacuum_pressure,
        num_cycles=num_cycles,
    )

    source: WellGroup = WellGroup(source, well_configuration=controller.wells, logger=controller.logger)

    expected_commands = []
    expected_values = []

    for _ in range(num_cycles):
        expected_commands.append("set_drawer")
        expected_values.append(
            kwargs2argline({
                "Zone": {"value": str(source), "unit": None},
                "Target State": {"value": "close", "unit": None},
                "Environment": {"value": "vacuum", "unit": None},
            })
        )
        expected_commands.append("set_vacuum")
        expected_values.append(
            kwargs2argline({
                "Zone": {"value": source.get_element_string(), "unit": None},
                "Target State": {"value": "on", "unit": None},
                "Pressure": {"value": vacuum_pressure, "unit": "mbar"},
            })
        )
        expected_commands.append("wait")
        expected_values.append(
            kwargs2argline({"duration": {"value": evac_time, "unit": "seconds"}})
        )
        expected_commands.append("set_drawer")
        expected_values.append(
            kwargs2argline({
                "Zone": {"value": str(source), "unit": None},
                "Target State": {"value": "close", "unit": None},
                "Environment": {"value": "inert", "unit": None},
            })
        )
        expected_commands.append("set_vacuum")
        expected_values.append(
            kwargs2argline({
                "Zone": {"value": source.get_element_string(), "unit": None},
                "Target State": {"value": "on", "unit": None},
                "Pressure": {"value": 1000, "unit": "mbar"},
            })
        )
        expected_commands.append("wait")
        expected_values.append(
            kwargs2argline({"duration": {"value": backfill_time, "unit": "seconds"}})
        )

    vac_zone = WellGroup("ISYNTH:1", controller.wells, logger=controller.logger)

    expected_commands.append("set_vacuum")
    expected_values.append(
        kwargs2argline({
            "Zone": {"value": vac_zone.get_element_string(), "unit": None},
            "Target State": {"value": "off", "unit": None},
            "Pressure": {"value": 1000, "unit": "mbar"},
        })
    )
    expected_commands.append("set_drawer")
    expected_values.append(
        kwargs2argline({
            "Zone": {"value": str(source), "unit": None},
            "Target State": {"value": "close", "unit": None},
            "Environment": {"value": "none", "unit": None},
        })
    )

    return [expected_commands, expected_values]


@autosuite_assertion
def test_heat_under_reflux(tmpdir: Path) -> List[List[str]]:

    controller = Controller(
        cmd_folder=tmpdir,
        element_config=element_config,
        system_liquids=system_liquids,
        statuses=statuses,
        stdout=False,
        logfile=(tmpdir / "log.txt"),
        verbosity=0,
        simulation=False,
        track_quantities=False,
    )

    wells = "ISYNTH:1"
    stir_rate = 100.0
    temperature = 72.0
    heating_hours = 1
    cooling_hours = 1
    condenser_temperature = 32.0
    ramp = 10.0

    R.heat_under_reflux(
        chmspd=controller,
        wells=wells,
        stir_rate=stir_rate,
        temperature=temperature,
        heating_hours=heating_hours,
        cooling_hours=cooling_hours,
        condenser_temperature=condenser_temperature,
        ramp=ramp,
    )

    wells = WellGroup(wells, controller.wells, logger=controller.logger)

    expected_commands = []
    expected_values = []

    expected_commands.append("set_reflux")
    expected_values.append(
        kwargs2argline({
            "Zone": {"value": wells.get_element_string(), "unit": None},
            "Target State": {"value": "on", "unit": None},
            "Chiller Temperature": {"value": condenser_temperature, "unit": "°C"},
        })
    )
    expected_commands.append("set_temperature")
    expected_values.append(
        kwargs2argline({
            "Zone": {"value": wells.get_element_string(), "unit": None},
            "Target State": {"value": "on", "unit": None},
            "Temperature": {"value": temperature, "unit": "°C"},
            "Ramp Speed": {"value": ramp, "unit": "°C/min"},
        })
    )
    expected_commands.append("unmount_all")
    expected_values.append(",end")
    expected_commands.append("set_stir")
    expected_values.append(
        kwargs2argline({
            "Zone": {"value": wells.get_element_string(), "unit": None},
            "Target State": {"value": "on", "unit": None},
            "Stir Rate": {"value": stir_rate, "unit": "rpm"},
        })
    )
    expected_commands.append("wait")
    expected_values.append(
        kwargs2argline({"duration": {"value": heating_hours*3600.0, "unit": "seconds"}})
    )
    expected_commands.append("set_temperature")
    expected_values.append(
        kwargs2argline({
            "Zone": {"value": wells.get_element_string(), "unit": None},
            "Target State": {"value": "on", "unit": None},
            "Temperature": {"value": 20, "unit": "°C"},
            "Ramp Speed": {"value": ramp, "unit": "°C/min"},
        })
    )
    expected_commands.append("wait")
    expected_values.append(
        kwargs2argline({"duration": {"value": cooling_hours*3600.0, "unit": "seconds"}})
    )
    expected_commands.append("set_temperature")
    expected_values.append(
        kwargs2argline({
            "Zone": {"value": wells.get_element_string(), "unit": None},
            "Target State": {"value": "off", "unit": None},
            "Temperature": {"value": 20, "unit": "°C"},
            "Ramp Speed": {"value": 0, "unit": "°C/min"},
        })
    )
    expected_commands.append("set_reflux")
    expected_values.append(
        kwargs2argline({
            "Zone": {"value": wells.get_element_string(), "unit": None},
            "Target State": {"value": "off", "unit": None},
            "Chiller Temperature": {"value": 0, "unit": "°C"},
        })
    )
    expected_commands.append("unmount_all")
    expected_values.append(",end")
    expected_commands.append("set_stir")
    expected_values.append(
        kwargs2argline({
            "Zone": {"value": wells.get_element_string(), "unit": None},
            "Target State": {"value": "off", "unit": None},
            "Stir Rate": {"value": 0, "unit": "rpm"},
        })
    )

    return [expected_commands, expected_values]


@autosuite_assertion
def test_filter_liquid(tmpdir: Path) -> List[List[str]]:

    controller = Controller(
        cmd_folder=tmpdir,
        element_config=element_config,
        system_liquids=system_liquids,
        statuses=statuses,
        stdout=False,
        logfile=(tmpdir / "log.txt"),
        verbosity=0,
        simulation=False,
        track_quantities=False,
    )

    source = "ISYNTH:1"
    needle = 1
    filtration_zone = "SPE"
    filtration_volume = 2.0
    collect_filtrate = True
    wash_liquid = "RACKR:1"
    wash_volume = 1.0
    collect_wash = True
    eluent = "ISYNTH:3"
    eluent_volume = 5.0

    R.filter_liquid(
        chmspd=controller,
        source=source,
        needle=needle,
        filtration_zone=filtration_zone,
        filtration_volume=filtration_volume,
        collect_filtrate=collect_filtrate,
        wash_liquid=wash_liquid,
        wash_volume=wash_volume,
        collect_wash=collect_wash,
        eluent=eluent,
        eluent_volume=eluent_volume,
    )

    source = WellGroup(source, controller.wells)
    eluent = WellGroup(eluent, controller.wells)
    wash_liquid = WellGroup(wash_liquid, controller.wells)
    filtration_zone = WellGroup(filtration_zone, controller.wells)

    waste = WellGroup("WASTE1", controller.wells)

    expected_commands = []
    expected_values = []

    expected_commands.append("transfer_liquid")
    expected_values.append(
        kwargs2argline({
            "Source Zone": {"value": str(source), "unit": None},
            "Destination Zone": {"value": str(WellGroup(filtration_zone.well_list, controller.wells)), "unit": None},
            "Volume": {"value": filtration_volume, "unit": "mL"},
            "Needle No.": {"value": needle, "unit": None},
            "Flow Rate (Source)": {"value": 20.0, "unit": "mL/min"},
            "Bottom-Up (Source)": {"value": int(True), "unit": None},
            "Distance (Source)": {"value": 3.0, "unit": "mm"},
            "Flow Rate (Destination)": {"value": 40.0, "unit": "mL/min"},
            "Bottom-Up (Destination)": {"value": int(False), "unit": None},
            "Distance (Destination)": {"value": 5.0, "unit": "mm"},
            "Rinse Volume": {"value": 2.0, "unit": "mL"},
            "Rinse Station No.": {"value": 1, "unit": None},
            "Airgap Volume": {"value": 0.01, "unit": "mL"},
            "Post-Airgap Volume": {"value": 0.0, "unit": "mL"},
            "Airgap Destination": {"value": str(waste), "unit": None},
            "Extra Volume": {"value": 0.0, "unit": "mL"},
            "Extra Volume Destination": {"value": str(waste), "unit": None},
            "Equilib. Time (Source)": {"value": 0.0, "unit": "s"},
            "Equilib. Time (Destination)": {"value": 0.0, "unit": "s"},
            "Multi. Aspiration Allowed": {
                "value": int(False),
                "unit": None,
            },
        })
    )

    if wash_volume > 0:
        expected_commands.append("transfer_liquid")
        expected_values.append(
            kwargs2argline({
                "Source Zone": {"value": str(wash_liquid), "unit": None},
                "Destination Zone": {"value": str(WellGroup(filtration_zone.well_list, controller.wells)), "unit": None},
                "Volume": {"value": wash_volume, "unit": "mL"},
                "Needle No.": {"value": needle, "unit": None},
                "Flow Rate (Source)": {"value": 20.0, "unit": "mL/min"},
                "Bottom-Up (Source)": {"value": int(True), "unit": None},
                "Distance (Source)": {"value": 3.0, "unit": "mm"},
                "Flow Rate (Destination)": {"value": 40.0, "unit": "mL/min"},
                "Bottom-Up (Destination)": {"value": int(False), "unit": None},
                "Distance (Destination)": {"value": 5.0, "unit": "mm"},
                "Rinse Volume": {"value": 2.0, "unit": "mL"},
                "Rinse Station No.": {"value": 1, "unit": None},
                "Airgap Volume": {"value": 0.01, "unit": "mL"},
                "Post-Airgap Volume": {"value": 0.0, "unit": "mL"},
                "Airgap Destination": {"value": str(waste), "unit": None},
                "Extra Volume": {"value": 0.0, "unit": "mL"},
                "Extra Volume Destination": {"value": str(waste), "unit": None},
                "Equilib. Time (Source)": {"value": 0.0, "unit": "s"},
                "Equilib. Time (Destination)": {"value": 0.0, "unit": "s"},
                "Multi. Aspiration Allowed": {
                    "value": int(False),
                    "unit": None,
                },
            })
        )

    if eluent_volume > 0:
        expected_commands.append("transfer_liquid")
        expected_values.append(
            kwargs2argline({
                "Source Zone": {"value": str(eluent), "unit": None},
                "Destination Zone": {"value": str(WellGroup(filtration_zone.well_list, controller.wells)), "unit": None},
                "Volume": {"value": eluent_volume, "unit": "mL"},
                "Needle No.": {"value": needle, "unit": None},
                "Flow Rate (Source)": {"value": 20.0, "unit": "mL/min"},
                "Bottom-Up (Source)": {"value": int(True), "unit": None},
                "Distance (Source)": {"value": 3.0, "unit": "mm"},
                "Flow Rate (Destination)": {"value": 40.0, "unit": "mL/min"},
                "Bottom-Up (Destination)": {"value": int(False), "unit": None},
                "Distance (Destination)": {"value": 5.0, "unit": "mm"},
                "Rinse Volume": {"value": 2.0, "unit": "mL"},
                "Rinse Station No.": {"value": 1, "unit": None},
                "Airgap Volume": {"value": 0.01, "unit": "mL"},
                "Post-Airgap Volume": {"value": 0.0, "unit": "mL"},
                "Airgap Destination": {"value": str(waste), "unit": None},
                "Extra Volume": {"value": 0.0, "unit": "mL"},
                "Extra Volume Destination": {"value": str(waste), "unit": None},
                "Equilib. Time (Source)": {"value": 0.0, "unit": "s"},
                "Equilib. Time (Destination)": {"value": 0.0, "unit": "s"},
                "Multi. Aspiration Allowed": {
                    "value": int(False),
                    "unit": None,
                },
            })
        )

    return [expected_commands, expected_values]


@autosuite_assertion
def test_set_isynth_drawers(tmpdir: Path) -> List[List[str]]:

    controller = Controller(
        cmd_folder=tmpdir,
        element_config=element_config,
        system_liquids=system_liquids,
        statuses=statuses,
        stdout=False,
        logfile=(tmpdir / "log.txt"),
        verbosity=0,
        simulation=False,
        track_quantities=False,
    )

    state = "open"
    env = "inert"

    R.set_isynth_drawers(chmspd=controller, state=state, environment=env)

    expected_commands = []
    expected_values = []

    isynth_drawers = [
        "ISYNTH:1",
        "ISYNTH:9",
        "ISYNTH:17",
        "ISYNTH:25",
        "ISYNTH:33",
        "ISYNTH:41",
    ]
    for drawer in isynth_drawers:

        zone = WellGroup(drawer, controller.wells, logger=controller.logger)

        expected_commands.append("set_drawer")
        expected_values.append(
            kwargs2argline({
                "Zone": {"value": str(zone), "unit": None},
                "Target State": {"value": state, "unit": None},
                "Environment": {"value": env, "unit": None},
            })
        )

    return [expected_commands, expected_values]
