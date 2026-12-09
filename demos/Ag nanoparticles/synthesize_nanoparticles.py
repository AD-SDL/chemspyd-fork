import json
import time
from pathlib import Path
from typing import Dict, List

from chemspyd import Controller, routines
from chemspyd.utils import WellUnion

# Instantiate controller
TEST = False
commands: Path = Path(__file__).parent.parent.parent / "_chemspyd_cmd"
target = commands if TEST else r"\\IPC5\Users\Operator\Desktop\Commands"
configuration: Path = Path(__file__).parent.parent.parent / "configuration"
elements: Path = configuration / "element_config.json"
sys_liquids: Path = configuration / "system_liquids.json"
statuses: Path = configuration / "statuses.json"
chmspd = Controller(
    cmd_folder=target,
    element_config=elements,
    system_liquids=sys_liquids,
    statuses=statuses,
    verbosity=2,
    simulation=TEST,
)

# Load experiments
with open("experiments.json", "r") as f:
    parameters: List[Dict[str, float]] = json.load(f)

# Define parameters of WellUnion instances
min_volume: float = 3
max_volume: float = 20

# Define locations
needle: int = 4
sys_water: str = "VALVEB:4"
milliQ_vials: List[str] = [
    "RACKR:17",
    "RACKR:8",
    "RACKR:18",
    "RACKR:28",
    "RACKR:9",
    "RACKR:19",
    "RACKR:29",
    "RACKR:10",
    "RACKR:20",
    "RACKR:30",
]
milliQ_h2o: WellUnion = WellUnion(
    milliQ_vials, min_volume=min_volume, max_volume=max_volume, init_volume=max_volume
)
na3_citrate: WellUnion = WellUnion(
    ["RACKR:1", "RACKR:11", "RACKR:21"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
)  # 60 mL
agno3: WellUnion = WellUnion(
    ["RACKR:2", "RACKR:12", "RACKR:22"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
)  # 60 mL
h2o2: WellUnion = WellUnion(
    ["RACKR:3", "RACKR:13"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
)  # 40 mL
kbr: WellUnion = WellUnion(
    ["RACKR:4", "RACKR:14"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
)  # 40 mL
nabh4: WellUnion = WellUnion(
    ["RACKR:5", "RACKR:15"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
)  # 40 mL
rxn_vials: List[str] = [f"ISYNTH:{i}" for i in range(1, 49)]
# spec_vials: List[str] = [f"RACKL:{i}" for i in range(33, 81)]

# Flow rates
src_flow: int = 20
dst_flow: int = 40


def liquid_transfer(source, destination, volume) -> None:
    chmspd.transfer_liquid(
        source.get_vial(-volume),
        destination,
        volume,
        needle,
        src_flow=src_flow,
        dst_flow=dst_flow,
        rinse_volume=0,
        airgap_dst=destination,
        extra_dst=destination,
    )


# # Dilution calculations
# spectro_vol: float = 2
# dilution_factor: float = 1.5
# np_vol: float = 2 * (1 / dilution_factor)

# Prime water pump
routines.prime_pumps(chmspd, 4, 30)

# # Dissolve solid reagents in water
# stock_volume: float = 20
# for reagent in [na3_citrate, agno3, h2o2, kbr, nabh4]:
#     chmspd.transfer_liquid(milliQ_h2o, reagent, stock_volume, needle)

# Open ISYNTH drawers
routines.set_isynth_drawers(chmspd, "open")

# Transfer milliQ water to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    liquid_transfer(milliQ_h2o, vial, experiment["Water"])

routines.prime_pumps(chmspd, 4, 4)
# Transfer Na citrate to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    liquid_transfer(na3_citrate, vial, experiment["Sodium Citrate"])

routines.prime_pumps(chmspd, 4, 4)
# Transfer AgNO3 to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    liquid_transfer(agno3, vial, experiment["Silver Nitrate"])

routines.prime_pumps(chmspd, 4, 4)
# Transfer H2O2 to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    liquid_transfer(h2o2, vial, experiment["Hydrogen Peroxide"])

routines.prime_pumps(chmspd, 4, 4)
# Transfer KBr to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    liquid_transfer(kbr, vial, experiment["Potassium Bromide"])

routines.prime_pumps(chmspd, 4, 4)
# Transfer NaBH4 to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    liquid_transfer(nabh4, vial, experiment["Sodium Borohydride"])

# Close ISYNTH drawers
routines.set_isynth_drawers(chmspd, "close")

# Stir for 2.5 minutes
chmspd.set_stir(rxn_vials, "on", 400)
sleep: int = 0 if TEST else 150
time.sleep(sleep)
chmspd.set_stir(rxn_vials, "off")

# Open ISYNTH drawers
routines.set_isynth_drawers(chmspd, "open")

# # Transfer reaction mixtures to spectroscopy vials
# for rxn_vial, spec_vial in zip(rxn_vials, spec_vials):
#     chmspd.transfer_liquid(rxn_vial, spec_vial, 1, needle, src_flow=src_flow, dst_flow=dst_flow)
#
# # Dilute spectroscopy vials
# chmspd.transfer_liquid(sys_water, spec_vials, 1, needle, src_flow=src_flow, dst_flow=dst_flow, multi_aspiration=True)
