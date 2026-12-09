import json
import tempfile

from chemspyd.utils import load_json, save_json
from ..utils import file_handling


@file_handling
def test_load_json(tmp_path: tempfile._TemporaryFileWrapper):
    d = {"k1": "v1", "k2": "v2"}
    json.dump(d, tmp_path)
    tmp_path.flush()

    loaded = load_json(tmp_path.name)
    assert loaded == d


@file_handling
def test_save_json(tmp_path: tempfile._TemporaryFileWrapper):
    d = {"k1": "v1", "k2": "v2"}
    save_json(d, tmp_path.name)

    with open(tmp_path.name, "r") as f:
        loaded = json.loads(f.read())

    assert loaded == d
