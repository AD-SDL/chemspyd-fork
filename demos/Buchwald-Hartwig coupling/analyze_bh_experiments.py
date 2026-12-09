import itertools
import pickle
import time
from pathlib import Path
from typing import List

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
hplc_status_file: Path = Path(
    "C:/Users/MatterLab/Aspuru-Guzik Lab Dropbox/Lab Manager Aspuru-Guzik/PythonScript/Chemspeed_HPLCMS/HPLCMS_status/HPLCMS_status.pkl"
)
hplc_job_dir: Path = Path(
    "C:/Users/MatterLab/Aspuru-Guzik Lab Dropbox/Lab Manager Aspuru-Guzik/PythonScript/Chemspeed_HPLCMS/jobs_submitted/"
)

chmspd = Controller(
    cmd_folder=target,
    element_config=elements,
    system_liquids=sys_liquids,
    statuses=statuses,
    verbosity=2,
    simulation=TEST,
)

# Load experiments
# with open("experiments.json", "r") as f:
#     parameters: List[Dict[str, float]] = json.load(f)

# Define parameters of WellUnion instances
min_volume: float = 3
max_volume: float = 20

# Define basic properties
needle: int = 1
sys_thf: str = "VALVEB:1"
sys_acn: str = "VALVEB:3"
src_flow: int = 20
dst_flow: int = 40
spe_locations: List[int] = [
    3,
    5,
    7,
    9,
    13,
    15,
    20,
    22,
    24,
    26,
    30,
    32,
    33,
    37,
    39,
    41,
    43,
    47,
    50,
    54,
    56,
    58,
    60,
    64,
]

# Define locations
# Reaction vials
rxn_vials: List[str] = [f"ISYNTH:{i}" for i in range(1, 49)]
spe_filter_cartridges: List[str] = [f"SPE_C:{i}" for i in spe_locations]
spe_filtrate_vials: List[str] = [f"SPE_D:{i}" for i in spe_locations]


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


def inject_to_hplc(
    job_name: str,
    source_zone: str,
    needle: int,
    dilution_solvent: str = "",
    dilution_volume: float = 0,
    repeats: int = 3,
    blank=False,
) -> None:
    wait_for_hplc_status("idle")
    submit_hplc_job(job_name)

    # make sure that the sample is mixed in the collection vial
    if blank is False:
        chmspd.transfer_liquid(
            source=dilution_solvent,
            destination=source_zone,
            volume=dilution_volume,
            needle=3,  # weird hard-coding here...
            src_flow=20,
            dst_flow=40,
            dst_bu=True,
            rinse_volume=0,
        )

        chmspd.transfer_liquid(
            source=source_zone,
            destination=source_zone,
            volume=2.0,
            needle=needle,
            src_flow=20,
            dst_flow=40,
            dst_bu=True,
            rinse_volume=0,
        )

    wait_for_hplc_status("ready")

    routines.inject_to_hplc(
        chmspd,
        source=source_zone,
        destination="INJECT_L:1",
        volume=0.25,
        needle=needle,
        dst_flow=0.10,
        equib_dst=30,
    )
    chmspd.wait(10)

    # Rinse injection port to avoid cross-contamination
    for _ in range(repeats):
        chmspd.transfer_liquid(
            source=sys_thf,
            destination="INJECT_WASH:1",  # TODO: Make zone for this if we dont have it
            volume=0.4,  # That is more than the actual volume of the port, but makes sure to flush everything
            needle=needle,
            src_flow=20,
            dst_flow=20,
            dst_bu=True,
            dst_distance=0,
            rinse_volume=0,
        )

        chmspd.transfer_liquid(
            source="INJECT_WASH:1",
            destination="WASTE1:1",
            volume=1.0,  # The transfer volume is larger to make sure that the entire volume is drawn
            needle=needle,
            src_flow=20,
            dst_flow=40,
            src_bu=True,
            src_distance=0,
            rinse_volume=0,
        )

    # Flushes the injection port in the inject position
    routines.inject_to_hplc(
        chmspd,
        source=sys_thf,
        destination="INJECT_I:1",
        needle=needle,
        volume=0.5,
        dst_flow=0.10,
        equib_dst=30,
    )

    # Empties the injection port and washes the needle
    chmspd.transfer_liquid(
        source="INJECT_WASH:1",
        destination="WASTE1:1",
        volume=1.0,  # The transfer volume is larger to make sure that the entire volume is drawn
        needle=needle,
        src_flow=20,
        dst_flow=40,
        src_bu=True,
        src_distance=0,
        rinse_volume=5,
    )


def inject_batch_to_hplc(
    job_names: List[str],
    filtrate_vials: List[str],
    dilution_solvent: str = "",
    dilution_volume: float = 0,
) -> None:
    for job_name, vial in zip(job_names, filtrate_vials):
        inject_to_hplc(
            job_name=job_name,
            source_zone=vial,
            needle=needle,
            dilution_solvent=dilution_solvent,
            dilution_volume=dilution_volume,
        )


def filter_and_inject_reactions(
    rxn_vials: list[str], filter_cartridges: list[str]
) -> None:
    cartridge_iterator = itertools.cycle(filter_cartridges)
    routines.set_isynth_drawers(chmspd, "open")

    job_names: list[str] = []
    for rxn in rxn_vials:
        cartridge = next(cartridge_iterator)
        # Use the cartridge and vial together
        print(f"Filtering {rxn} through {cartridge}.")
        job_names.append(f"Buchwald_Hartwig_{rxn.split(':')[-1]}")
        routines.filter_liquid(
            chmspd,
            source=rxn,
            needle=3,  # ATTN: problematic here...
            filtration_zone=cartridge,
            filtration_volume=0.1,
            collect_filtrate=True,
            eluent=sys_acn,  # TODO: Check with Leticia
            eluent_volume=3,  # TODO: Check with Leticia
        )

        if cartridge == filter_cartridges[-1]:
            # Close ISYNTH drawers once done with them
            routines.set_isynth_drawers(chmspd, "close")

            # Inject filtrate into HPLC
            inject_batch_to_hplc(
                job_names=job_names,
                filtrate_vials=spe_filtrate_vials,
                dilution_solvent=sys_acn,
                dilution_volume=2.0,
            )

            # Check if the last cartridge in the cycle is used
            input(
                "One cycle completed. Please switch out the SPE cartridges.\nPress [Enter] to continue..."
            )
            job_names = []
            routines.prime_pumps(chmspd, needle, 30)
            routines.prime_pumps(chmspd, 3, 30)
            routines.set_isynth_drawers(chmspd, "open")


def wait_for_hplc_status(status: str) -> None:
    hplc_status: str = ""

    while hplc_status != status:
        try:
            with open(hplc_status_file, "rb") as f:
                status_file = pickle.load(f)
            hplc_status = status_file["status"]
        except (FileNotFoundError, PermissionError, KeyError):
            hplc_status = ""

        time.sleep(5)


def submit_hplc_job(job_name: str) -> None:
    job_settings: dict = {
        "name": job_name,
        "itype": "characterization_1st",
        "targets": [
            {
                "name": job_name,
                "type": "product",
                "smiles": "CC1=CC=C(NC2=CN=CC=C2)C=C1",
            }
        ],
    }

    with open(hplc_job_dir / f"{job_name}.pkl", "wb") as f:
        pickle.dump(job_settings, f)


if __name__ == "__main__":
    # Prime pumps
    # routines.prime_pumps(chmspd, needle, 30)
    # routines.prime_pumps(chmspd, 3, 30)

    # run a blank hplc injection
    inject_to_hplc("blank", "VALVEB:1", needle, blank=True)

    input("")

    # Filter reactions by iterating through the reaction vials and the SPE cartridges.
    # Need to reload SPE cartridges periodically
    filter_and_inject_reactions(rxn_vials, spe_filter_cartridges)
