from pathlib import Path

import pytest

from nord.g2.file import Patch as G2Patch
from nord.nm1.file import Patch
from nord.nm2g2 import PatchConverter


@pytest.mark.parametrize("encoding", ["latin-1", "utf-8"])
def test_classic_notes_do_not_block_conversion(tmp_path, encoding):
    source = Path(__file__).with_name("testformantosc.pch").read_bytes()
    path = tmp_path / "notes.pch"
    path.write_bytes(source + "\r\n[Notes]\r\n© René\r\n[/Notes]\r\n".encode(encoding))
    assert Patch(str(path)).textpad.strip() == "© René"

    output = str(tmp_path / "notes.pch2")
    PatchConverter(str(path)).convert(output_filename=output)
    assert G2Patch(output).voice.modules


@pytest.mark.parametrize("name, encoding, expected", [
    ("A\xa0B", "latin-1", "A B"),
    ("A\x92B", "latin-1", "A?B"),
    ("A€B", "utf-8", "A?B"),
])
def test_classic_module_label(tmp_path, name, encoding, expected):
    source = Path(__file__).with_name("testformantosc.pch").read_text()
    path = tmp_path / "label.pch"
    path.write_bytes(source.replace("FormantOsc1", name).encode(encoding))
    output = str(tmp_path / "label.pch2")
    PatchConverter(str(path)).convert(output_filename=output)
    assert expected in [m.name for m in G2Patch(output).voice.modules]
