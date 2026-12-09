import tempfile

from chemspyd.utils import read_csv, write_csv
from ..utils import file_handling


@file_handling
def test_read_csv(tmp_path: tempfile._TemporaryFileWrapper):
    with open(tmp_path.name, "w") as f:
        f.write("1")

    status = read_csv(tmp_path.name, single_line=True)
    assert status[0] == "1"


@file_handling
def test_write_csv(tmp_path: tempfile._TemporaryFileWrapper):
    write_csv([["1", "command"], ["2", "end"]], file_name=tmp_path.name)
    with open(tmp_path.name, "r") as f:
        lines = f.read().splitlines()

    assert lines == ["1,command", "2,end"]
