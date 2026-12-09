from pathlib import Path
from time import sleep
from multiprocessing import Queue
from typing import Any, Dict, List, Union


class AutoSuiteSimulator:
    """
    AutoSuiteSimulator class for simulating the activity of the AutoSuite Manager via Python.
    """

    def __init__(
        self,
        command_file: Union[str, Path],
        response_file: Union[str, Path],
        status_file: Union[str, Path],
        return_file: Union[str, Path],
        zones_file: Union[str, Path],
        queue: Queue,
    ) -> None:
        self.command_file = Path(command_file)
        self.response_file = Path(response_file)
        self.status_file = Path(status_file)
        self.return_file = Path(return_file)
        self.zones_file = Path(zones_file)

        self.q = queue

        self.wait_time = 0.1

    def __call__(self) -> None:
        """Runs the simulator"""

        while True:  # TODO: fix while condition

            sleep(0.5)
            self.response_file.write_text("1,end\n")  # set status to IDLE
            self.command_file.write_text("0,none")
            self.new_command = False
            sleep(0.5)

            while not self.new_command:
                if self.command is not None:
                    self.q.put((self.command, self.command_kwargs))
                    self.new_command = True
                    # TODO: export CSV for STATUS.CSV

            sleep(0.5)
            self.response_file.write_text("0,end")  # set status to BUSY
            sleep(0.5)

    @property
    def command(self) -> Union[str, None]:
        """
        Reads the current command from command.csv

        Returns:
            str: first line of the command file
        """
        curr = self.command_file.read_text().split("\n")[0].split(",")[-1]

        if curr and curr != "none":
            return curr
        else:
            return None

    @property
    def command_kwargs(self) -> Union[str, None]:
        """
        Reads the values of the current command from command.csv

        Returns:
            str: second line of the command file
        """
        kwargs = self.command_file.read_text().split("\n")[1]

        if kwargs:
            return kwargs
        else:
            return None

    @property
    def zones(self) -> List[str]:
        """
        Reads the available zones from zones.csv

        Returns:
            List[str]: list of available zone names
        """
        z = self.zones_file.read_text()
        return z.split(";")

    def update_status(self, status: int) -> None:
        """
        Updates the status in status.csv to the given status

        Args:
            status (int): the status to be updated to
        """
        with open(self.status_file, "w") as f:
            f.write(str(status))

    def update_return(self, return_value: str) -> None:
        """
        Updates the return value in return.csv to the given value

        Args:
            return_value (str): the return value
        """
        with open(self.return_file, "w") as f:
            f.write(return_value)

    def update_response(self, response: str) -> None:
        """
        Updates the response value in response.csv to the given value

        Args:
            return_value (str): the response value
        """
        with open(self.response_file, "w") as f:
            f.write(response)

    def _transfer_volume(
        self,
        airgap: float = 0.0,
        airgap_dst: str = "",
        destination: str = "",
        dst_bu: bool = True,
        dst_distance: float = 0.0,
        dst_flow: float = 10.0,
        equib_dst: float = 0.0,
        equib_src: float = 0.0,
        extra_dst: str = "",
        extra_volume: float = 0.0,
        multiple_asp: bool = False,
        needle: int = 0,
        post_airgap: float = 0.0,
        rinse_flow: float = 0.0,
        rinse_stn: int = 0,
        rinse_volume: float = 0.0,
        source: str = "",
        src_bu: bool = True,
        src_distance: float = 0.0,
        src_flow: float = 10.0,
        volume: float = 0.0,
    ) -> Dict[str, Any]:
        """
        Simulator of the `transfer_volume` function from Manager.app tasks

        Returns:
            Dict: dict of values that would be run on the manager app
        """
        if rinse_stn == 1:
            if needle == 0:
                needle_list = [1, 2, 3, 4]
            else:
                needle_list = [needle]
        elif rinse_stn == 2:
            if needle == 0:
                needle_list = [1, 2, 3, 4]
            else:
                needle_list = [needle]
        else:
            raise ValueError(
                f"'rinse_stn' must be either 1 or 2. Received: {rinse_stn}"
            )

        return_values = locals()
        return_values["needle"] = needle_list

        return return_values

    def placeholder_command(self, values: str):
        """
        Generic command for testing and development
        """
        self.return_file.write_text(f"1,placeholder_command\n{values}")

    def transfer_liquid(self, values: str):
        """
        Simulator of the `transfer_liquid` task from the manager app
        """
        arg_types = {
            "source": str,
            "destination": str,
            "volume": float,
            "needle": int,
            "src_flow": float,
            "src_bu": bool,
            "src_distance": float,
            "dst_flow": float,
            "dst_bu": bool,
            "dst_distance": float,
            "rinse_volume": float,
            "rinse_stn": int,
            "airgap": float,
            "post_airgap": float,
            "airgap_dst": str,
            "extra_volume": float,
            "extra_dst": str,
            "equib_src": float,
            "equib_dst": float,
            "multiple_asp": bool,
        }

        args = {
            arg_name: arg_type(value)
            for arg_name, arg_type, value in zip(
                arg_types.keys(), arg_types.values(), values.split(",")
            )
        }

        rinse_flow = min(args["rinse_volume"] * 15 / 60, 0.000099 / 60)
        args["rinse_flow"] = rinse_flow

        self._transfer_volume(**args)
