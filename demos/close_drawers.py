from pathlib import Path

from chemspyd import Controller, routines

# Instantiate controller
TEST = False
commands: Path = Path(__file__).parent.parent / "_chemspyd_cmd"
target = commands if TEST else r"\\IPC5\Users\Operator\Desktop\Commands"
configuration: Path = Path(__file__).parent.parent / "configuration"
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


if __name__ == "__main__":
    # Close ISYNTH drawers
    routines.set_isynth_drawers(chmspd, "close")
    chmspd.unmount_all()
