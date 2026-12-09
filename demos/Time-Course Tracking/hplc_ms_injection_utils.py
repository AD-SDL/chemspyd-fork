import pickle
import time
from pathlib import Path
from typing import Dict, List

from chemspyd import Controller, routines

# Paths for HPLC-MS jobs
hplc_status_file: Path = Path(
    "C:/Users/MatterLab/Aspuru-Guzik Lab Dropbox/Lab Manager Aspuru-Guzik/PythonScript/Chemspeed_HPLCMS/HPLCMS_status/HPLCMS_status.pkl"
)
hplc_job_dir: Path = Path(
    "C:/Users/MatterLab/Aspuru-Guzik Lab Dropbox/Lab Manager Aspuru-Guzik/PythonScript/Chemspeed_HPLCMS/jobs_submitted/"
)


# Define basic properties
NEEDLE: int = 1
SYS_THF: str = "VALVEB:1"
INJECTION_VOL: float = 0.25


def inject_to_hplc_with_wash(
    chmspd: Controller,
    job_name: str,
    targets: List[Dict[str, str]],
    source_zone: str,
    repeats: int = 3,
) -> None:
    wait_for_hplc_status("idle")
    submit_hplc_job(job_name, targets)
    wait_for_hplc_status("ready")

    routines.inject_to_hplc(
        chmspd,
        source=source_zone,
        destination="INJECT_L:1",
        volume=INJECTION_VOL,
        needle=NEEDLE,
        dst_flow=0.10,
        equib_dst=30,
    )
    chmspd.wait(10)

    # Rinse injection port to avoid cross-contamination
    for _ in range(repeats):
        chmspd.transfer_liquid(
            source=SYS_THF,
            destination="INJECT_WASH:1",  # TODO: Make zone for this if we dont have it
            volume=0.4,  # That is more than the actual volume of the port, but makes sure to flush everything
            needle=NEEDLE,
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
        needle=NEEDLE,
        src_flow=20,
        dst_flow=40,
        src_bu=True,
        src_distance=0,
        rinse_volume=0,
    )

    # Flushes the injection port in the inject position
    routines.inject_to_hplc(
        chmspd,
        source=SYS_THF,
        destination="INJECT_I:1",
        needle=NEEDLE,
        volume=INJECTION_VOL,
        dst_flow=0.1,
        equib_dst=0,
    )

    # Empties the injection port and washes the needle
    chmspd.transfer_liquid(
        source="INJECT_WASH:1",
        destination="WASTE1:1",
        volume=1.0,  # The transfer volume is larger to make sure that the entire volume is drawn
        needle=NEEDLE,
        src_flow=20,
        dst_flow=40,
        src_bu=True,
        src_distance=0,
        rinse_volume=5,
    )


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


def submit_hplc_job(job_name: str, targets: List[Dict[str, str]]) -> None:
    job_settings: dict = {
        "name": job_name,
        "itype": "characterization_1st",
        "targets": targets,
    }

    with open(hplc_job_dir / f"{job_name}.pkl", "wb") as f:
        pickle.dump(job_settings, f)
