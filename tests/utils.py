from typing import Dict, Any

import time
import tempfile
from pathlib import Path
from functools import wraps
from inspect import ismethod
from multiprocessing import Process, Queue

from .autosuite import AutoSuiteSimulator as ASSim


def file_handling(func):
    """
    Wrapper function that provides a temporary file to functions that deal handle files
    """
    if ismethod(func):

        @wraps(func)
        def wrapper(self, tmp_path, *args, **kwargs):
            with tempfile.NamedTemporaryFile(mode="w+") as tmp_path:
                func(self, tmp_path, *args, **kwargs)

    else:

        @wraps(func)
        def wrapper(tmp_path, *args, **kwargs):
            with tempfile.NamedTemporaryFile(mode="w+") as tmp_path:
                func(tmp_path, *args, **kwargs)

    return wrapper


def commands_handling(func):
    """
    Wrapper function that provides a temporary commands directory with all the
    necessary csv files to the functions that deal with the commands folder.
    """
    if ismethod(func):

        @wraps(func)
        def wrapper(self, tmpdir, *args, **kwargs):
            with tempfile.TemporaryDirectory() as temp_dir_name:
                tmpdir = Path(temp_dir_name)
                commands_file = tmpdir / "commands.csv"
                status_file = tmpdir / "status.csv"
                response_file = tmpdir / "response.csv"
                return_file = tmpdir / "return.csv"

                commands_file.write_text("")
                status_file.write_text("")
                response_file.write_text("")
                return_file.write_text("")

                func(self, tmpdir, *args, **kwargs)

    else:

        @wraps(func)
        def wrapper(tmpdir, *args, **kwargs):
            with tempfile.TemporaryDirectory() as temp_dir_name:
                tmpdir = Path(temp_dir_name)
                commands_file = tmpdir / "commands.csv"
                status_file = tmpdir / "status.csv"
                response_file = tmpdir / "response.csv"
                return_file = tmpdir / "return.csv"

                commands_file.write_text("")
                status_file.write_text("")
                response_file.write_text("")
                return_file.write_text("")

                func(tmpdir, *args, **kwargs)

    return wrapper


def autosuite_handling(func):
    """
    Wrapper function that runs an AutoSuite simulator for all
    the functions that need to deal with the AutoSuite manager.
    """

    @wraps(func)
    def wrapper(tmpdir, *args, **kwargs):
        with tempfile.TemporaryDirectory() as temp_dir_name:
            tmpdir = Path(temp_dir_name)
            commands_file = tmpdir / "command.csv"
            status_file = tmpdir / "status.csv"
            response_file = tmpdir / "response.csv"
            return_file = tmpdir / "return.csv"
            zones_file = tmpdir / "zones.csv"

            commands_file.write_text("")
            status_file.write_text("")
            response_file.write_text("")
            return_file.write_text("")
            zones_file.write_text(
                "ISYNTH;RACKL;RACKR;SPE_C;SPE_D;SPE_W;SOLID;INJECT_L;INJECT_I;VALVEB;WASTE;MTP48;RACK4ML;WASTE1;WASTE2"
            )

            q: Queue = Queue()
            autosuite_sim = ASSim(
                command_file=commands_file,
                response_file=response_file,
                status_file=status_file,
                return_file=return_file,
                zones_file=zones_file,
                queue=q,
            )
            p = Process(name="AutoSuiteSimulator", target=autosuite_sim, daemon=True)
            p.start()

            time.sleep(3)

            func(tmpdir, *args, **kwargs)

            p.terminate()

    return wrapper


def autosuite_assertion(func):
    """
    Wrapper function that runs an AutoSuite simulator for all
    the functions that need to deal with the AutoSuite manager.
    """
    @wraps(func)
    def wrapper(tmpdir, *args, **kwargs):
        with tempfile.TemporaryDirectory() as temp_dir_name:
            tmpdir = Path(temp_dir_name)
            commands_file = tmpdir / "command.csv"
            status_file = tmpdir / "status.csv"
            response_file = tmpdir / "response.csv"
            return_file = tmpdir / "return.csv"
            zones_file = tmpdir / "zones.csv"
            log_file = tmpdir / "log.txt"

            commands_file.touch(exist_ok=True)
            status_file.touch(exist_ok=True)
            response_file.touch(exist_ok=True)
            return_file.touch(exist_ok=True)
            zones_file.touch(exist_ok=True)
            log_file.touch(exist_ok=True)
            zones_file.write_text(
                "ISYNTH;RACKL;RACKR;SPE_C;SPE_D;SPE_W;SOLID;INJECT_L;INJECT_I;VALVEB;WASTE;MTP48;RACK4ML;WASTE1;WASTE2"
            )

            q: Queue = Queue()
            autosuite_sim = ASSim(
                command_file=commands_file,
                response_file=response_file,
                status_file=status_file,
                return_file=return_file,
                zones_file=zones_file,
                queue=q
            )

            p = Process(name="AutoSuiteSimulator", target=autosuite_sim, daemon=True)
            p.start()

            time.sleep(0.5)
            func_return = func(tmpdir, *args, **kwargs)

            if isinstance(func_return, tuple):
                correct_command, correct_values = func_return
                correct_command, correct_values = [correct_command], [correct_values]
            elif isinstance(func_return, list):
                correct_command, correct_values = func_return
            else:
                raise ValueError(
                    f"`autosuite_assertion` decorated function `{func.__name__}`"
                    f" is expected to return either tuple of correct command and values"
                    f" or a list of tuple of correct commands and values. Returned: {func_return}"
                )

            for cmd, val in zip(correct_command, correct_values):

                comamnd, values = q.get()

                assert cmd == comamnd
                assert val == values

            try:
                log = log_file.read_text()  # noqa: F841
            except FileNotFoundError:  # in case the test is without logger
                pass

            p.terminate()

    return wrapper


def kwargs2argline(kwargs: Dict[str, Dict[str, Any]]) -> str:
    """
    Converts command kwargs to arg line written to `command.csv` by executor.
    """
    return ",".join([str(kwargs[kwarg]["value"]) for kwarg in kwargs]) + ",end"
