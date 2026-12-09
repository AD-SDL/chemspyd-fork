import json
from pathlib import Path
from typing import Dict, List, Union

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
with open("all_experiments.json", "r") as f:
    parameters: List[Dict[str, float]] = json.load(f)

# Define parameters of WellUnion instances
min_volume: float = 3
max_volume: float = 20

# Define basic properties
rxn_time: int = 0 if TEST else 16 * 3600  # 16 hours to seconds
rxn_temp: int = 60  # °C
needle: int = 1
sys_thf: str = "VALVEB:1"
rxn_vials: List[str] = [f"ISYNTH:{i}" for i in range(1, 49)]
src_flow: int = 20
dst_flow: int = 40

# Define locations
# # Reagents
p_toluidine: WellUnion = WellUnion(
    ["RACKR:1", "RACKR:11"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
)  # 40 mL
m_bromopyridine: WellUnion = WellUnion(
    ["RACKR:2", "RACKR:12", "RACKR:22"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
    randomize=False,
)  # 40 mL
# # Bases
mtbd: WellUnion = WellUnion(
    ["RACKR:3", "RACKR:13"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
)  # 40 mL
btmg: WellUnion = WellUnion(
    ["RACKR:4", "RACKR:14"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
)  # 40 mL
# # Ligands
tbu_xphos: str = "RACKR:5"
p_otol3: str = "RACKR:6"
johnphos: str = "RACKR:7"
p_tbu3: str = "RACKR:8"
xphos: str = "RACKR:15"
ruphos: str = "RACKR:16"
brettphos: str = "RACKR:17"
sphos: str = "RACKR:18"
# # Internal standard
tmb: WellUnion = WellUnion(
    ["RACKR:29", "RACKR:30"],
    min_volume=min_volume,
    max_volume=max_volume,
    init_volume=max_volume,
)  # 40 mL

base_names: List[str] = ["MTBD", "BTMG"]
ligand_names: List[str] = [
    "tBuXPhos",
    "P(o-tol)3",
    "JohnPhos",
    "P(t-Bu)3",
    "XPhos",
    "RuPhos",
    "BrettPhos",
    "SPhos",
]

# Lookup table for categorical variables
lookup: Dict[str, Union[str, WellUnion]] = {
    # Bases
    "MTBD": mtbd,
    "BTMG": btmg,
    # Ligands
    "tBuXPhos": tbu_xphos,
    "P(o-tol)3": p_otol3,
    "JohnPhos": johnphos,
    "P(t-Bu)3": p_tbu3,
    "XPhos": xphos,
    "RuPhos": ruphos,
    "BrettPhos": brettphos,
    "SPhos": sphos,
}


def liquid_transfer(source, destination, volume) -> None:
    if isinstance(source, WellUnion):
        source = source.get_vial(-volume)
    chmspd.transfer_liquid(
        source,
        destination,
        volume,
        needle,
        src_flow=src_flow,
        dst_flow=dst_flow,
        rinse_volume=0,
        airgap_dst=destination,
        extra_dst=destination,
    )


# Prime THF pump
routines.prime_pumps(chmspd, needle, 30)

# Do Schlenk cycles on rxn vials with catalyst in them. Defaults to 60 s of evacuation and 30 s of backfilling.
routines.do_schlenk_cycles(chmspd, rxn_vials, num_cycles=5)

# Open ISYNTH drawers
routines.set_isynth_drawers(chmspd, "open", environment="inert")

# # Transfer DMSO to reaction vessels
# for experiment, vial in zip(parameters, rxn_vials):
#     liquid_transfer(dmso, vial, experiment["DMSO"])

# routines.prime_pumps(chmspd, needle, 4)
# Transfer ligand to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    ligand = [key for key, value in experiment.items() if key in ligand_names][0]
    liquid_transfer(lookup[ligand], vial, experiment[ligand]["quantity"])

routines.prime_pumps(chmspd, needle, 4)
# Transfer amine to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    liquid_transfer(p_toluidine, vial, experiment["4-toluidine"]["quantity"])

routines.prime_pumps(chmspd, needle, 4)
# Transfer halide to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    liquid_transfer(m_bromopyridine, vial, experiment["3-bromopyridine"]["quantity"])

routines.prime_pumps(chmspd, needle, 4)
# Transfer base to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    base = [key for key, value in experiment.items() if key in base_names][0]
    liquid_transfer(lookup[base], vial, experiment[base]["quantity"])

# Close ISYNTH drawers
routines.set_isynth_drawers(chmspd, "close")

# # Start stirring for 16 hours
# chmspd.set_stir(rxn_vials, "on", 200)

# # Heat reactions to 60 °C
# chmspd.set_temperature(temp_zone="ISYNTH", state="on", temperature=rxn_temp, ramp=10)
# chmspd.wait(rxn_time)

# chmspd.set_temperature(temp_zone="ISYNTH", state="off", temperature=20, ramp=10)

# chmspd.set_stir(rxn_vials, "off")

# Heat & stir under reflux
routines.heat_under_reflux(
    chmspd,
    "ISYNTH:1",
    stir_rate=200,
    temperature=rxn_temp,
    heating_hours=16,
    cooling_hours=1,
    ramp=10,
)

# Open ISYNTH drawers
routines.set_isynth_drawers(chmspd, "open")

routines.prime_pumps(chmspd, needle, 4)
# Transfer internal standard to reaction vessels
for experiment, vial in zip(parameters, rxn_vials):
    liquid_transfer(tmb, vial, experiment["Trimethoxybenzene"]["quantity"])

# Close ISYNTH drawers
routines.set_isynth_drawers(chmspd, "close")
