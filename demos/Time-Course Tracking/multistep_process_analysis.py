import datetime
import time
from pathlib import Path
from typing import Dict, List, Union

from chemspyd import Controller
from chemspyd.utils import WellUnion
from hplc_ms_injection_utils import inject_to_hplc_with_wash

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
    verbosity=3,
    simulation=TEST,
)

# SMILES for HPLC-MS
tmob_smiles: str = "COc1cc(OC)cc(OC)c1"
acid_smiles: str = "COc1ccccc1C(O)=O"
intermediate_smiles_deriv: str = "COc1ccccc1C(OC)=O"
amine_smiles: str = "CNCc1cc2ccccc2cc1"
product_smiles: str = "COc1ccccc1C(NCc2cc3ccccc3cc2)=O"

# Targets for each step
step1_targets: List[Dict[str, str]] = [
    # {"name": "trimethoxybenzene", "smiles": tmob_smiles, "type": "product"},
    # {"name": "2-methoxybenzoic acid", "smiles": acid_smiles, "type": "product"},
    # {"name": "imidazole", "smiles": "C1=CN=CN1", "type": "product"},
    {"name": "intermediate", "smiles": intermediate_smiles_deriv, "type": "product"}
]
step2_targets: List[Dict[str, str]] = [
    # {"name": "trimethoxybenzene", "smiles": tmob_smiles, "type": "product"},
    # {"name": "intermediate", "smiles": intermediate_smiles_deriv, "type": "product"},
    # {"name": "naphthalen-2-ylmethanamine", "smiles": amine_smiles, "type": "product"},
    # {"name": "imidazole", "smiles": "C1=CN=CN1", "type": "product"},
    {
        "name": "2-methoxy-N-(naphthalen-2-ylmethyl)benzamide",
        "smiles": product_smiles,
        "type": "product",
    }
]

# Define parameters of WellUnion instances
min_rxn: float = 0.5
min_stock: float = 2.5
max_rxn: float = 4
max_stock: float = 20

# Define basic properties
rxn_time_step1: int = 0 if TEST else 4  # hours
rxn_time_quench: int = 0 if TEST else 1.5  # hours
rxn_time_step2: int = 0 if TEST else 6  # hours
sampling_interval: int = 0 if TEST else 0.25  # hours
needle: int = 1
sys_thf: str = "VALVEB:1"
src_flow: int = 20
dst_flow: int = 40

# Define quantities
aliquot_volume: float = 0.15
tmob_volume: float = 0.54
acid_volume: float = 0.54
cdi_volume: float = 2.16
naome_volume: float = 0.5
water_volume: float = 0.1
amine_volume: float = 0.54

# Define locations
# Reaction vials: 96 mL across 4 mL vials
rxn_vials_step1: WellUnion = WellUnion(
    [f"RACK4ML:{i}" for i in range(1, 13)],
    min_volume=min_rxn,
    max_volume=max_rxn,
    init_volume=1.08,
)
rxn_vials_step2: WellUnion = WellUnion(
    [f"RACK4ML:{i}" for i in range(13, 25)],
    min_volume=min_rxn,
    max_volume=max_rxn,
    init_volume=1.08,
)

# # Reagents
trimethoxybenzene: str = "RACKR:1"
o_meo_benzoic_acid: str = "RACKR:2"
cdi: WellUnion = WellUnion(
    ["RACKR:3", "RACKR:13", "RACKR:23"],
    min_volume=min_stock,
    max_volume=max_stock,
    init_volume=max_stock,
)  # 60 mL
water: str = "RACKR:4"
naphth_2_methanamine: str = "RACKR:5"
naome: WellUnion = WellUnion(
    ["RACKR:29", "RACKR:30"],
    min_volume=min_stock,
    max_volume=max_stock,
    init_volume=max_stock,
)  # 40 mL

# Generator for derivatization vials
deriv_vials: List[str] = [f"MTP48:{i}" for i in range(1, 49)]


def get_deriv_vial():
    yield from deriv_vials


deriv_vial_gen = get_deriv_vial()


def liquid_transfer(
    source: Union[str, WellUnion], destination: Union[str, WellUnion], volume: float
) -> None:
    if isinstance(source, WellUnion):
        source = source.get_vial(-volume)
    if isinstance(destination, WellUnion):
        destination = destination.add_to_all(volume)
    chmspd.transfer_liquid(
        source,
        destination,
        volume,
        needle,
        src_flow=src_flow,
        dst_flow=dst_flow,
        dst_bu=False,
        dst_distance=15,
        equib_dst=3,
        rinse_volume=2,
        airgap_dst=destination,
        extra_dst=destination,
        multi_aspiration=True,
    )


def get_rxn_time(
    current_time: datetime.datetime, start_time: datetime.datetime
) -> float:
    return (current_time - start_time).total_seconds() / 3600


def get_sample_time(
    current_time: datetime.datetime, start_time: datetime.datetime
) -> float:
    return (current_time - start_time).total_seconds() / 3600


def sample_rxn(
    rxn: WellUnion, t0: datetime.datetime, step: int, targets: List[Dict[str, str]]
) -> datetime.datetime:
    # Sample reaction
    aliquot: str = rxn.get_vial(-aliquot_volume)
    deriv_vial: str = next(deriv_vial_gen)
    now = datetime.datetime.now()
    chmspd.transfer_liquid(
        aliquot,
        deriv_vial,
        aliquot_volume,
        needle,
        src_distance=0.5,
        airgap_dst=deriv_vial,
        extra_dst=deriv_vial,
        rinse_volume=2,
    )

    # Derivatize intermediate
    naome_src = naome.get_vial(-naome_volume)
    chmspd.transfer_liquid(
        naome_src,
        deriv_vial,
        naome_volume,
        needle,
        airgap_dst=deriv_vial,
        extra_dst=deriv_vial,
        rinse_volume=0,
    )

    # Mix well
    chmspd.transfer_liquid(
        deriv_vial,
        deriv_vial,
        0.4,
        needle,
        airgap_dst=deriv_vial,
        extra_dst=deriv_vial,
        rinse_volume=0,
    )

    # Inject to HPLC-MS
    elapsed: float = round(get_rxn_time(now, t0), 3)
    job_name = f"step{step}_t{elapsed}"
    inject_to_hplc_with_wash(chmspd, job_name, targets, deriv_vial, repeats=1)

    return now


# # Prime THF pump
# routines.prime_pumps(chmspd, needle, 30)

# # Add trimethoxybenzene internal standard to reaction vials
# for rxn in [rxn_vials_step1, rxn_vials_step2]:
#     liquid_transfer(trimethoxybenzene, rxn, tmob_volume)

# # Add o-methoxybenzoic acid and THF to reaction vials
# for rxn in [rxn_vials_step1, rxn_vials_step2]:
#     liquid_transfer(o_meo_benzoic_acid, rxn, acid_volume)

# Stir at 400 rpm
chmspd.set_stir("RACK4ML", "on", 400)

# Record reaction start time
t0_step1 = datetime.datetime.now()

last_sample_time: datetime.datetime = sample_rxn(
    rxn_vials_step1, t0_step1, 1, step1_targets
)

# Add CDI to reaction vials
for rxn in [rxn_vials_step1, rxn_vials_step2]:
    # liquid_transfer(cdi, rxn, cdi_volume, multi_aspir=False)
    for vial in rxn.add_to_all(cdi_volume):
        chmspd.transfer_liquid(
            cdi.get_vial(-cdi_volume),
            vial,
            cdi_volume,
            needle,
            equib_dst=3,
            dst_bu=False,
            dst_distance=15,
            airgap_dst=vial,
            extra_dst=vial,
            rinse_volume=0,
        )

while get_rxn_time(datetime.datetime.now(), t0_step1) <= rxn_time_step1:
    while (
        get_sample_time(datetime.datetime.now(), last_sample_time) < sampling_interval
    ):
        time.sleep(1)
    last_sample_time = sample_rxn(rxn_vials_step1, t0_step1, 1, step1_targets)

# After 4 hours, add water to quench CDI in first step
liquid_transfer(water, rxn_vials_step2, water_volume)

# Stir for 90 minutes
chmspd.wait(rxn_time_quench * 3600)

# Record reaction start time
t0_step2 = datetime.datetime.now()

# Add naphthalen-2-ylmethanamine to reaction vials
liquid_transfer(naphth_2_methanamine, rxn_vials_step2, amine_volume)

while get_rxn_time(datetime.datetime.now(), t0_step2) <= rxn_time_step2:
    while (
        get_sample_time(datetime.datetime.now(), last_sample_time) < sampling_interval
    ):
        time.sleep(1)
    last_sample_time = sample_rxn(rxn_vials_step2, t0_step2, 2, step2_targets)


# Stop stirring
chmspd.set_stir("RACK4ML", "off")
