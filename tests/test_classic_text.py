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
