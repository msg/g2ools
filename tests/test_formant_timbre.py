from pathlib import Path

import pytest

from nord.g2.file import Patch
from nord.nm2g2 import PatchConverter


@pytest.mark.parametrize("connected", [False, True])
def test_formant_timbre_seed(tmp_path, connected):
    source = Path(__file__).with_name("testformantosc.pch").read_text()
    if not connected:
        source = source.replace("1 1 2 0 2 3 1", "")
    path = tmp_path / "formant.pch"
    path.write_text(source)
    output = str(tmp_path / "formant.pch2")
    PatchConverter(str(path)).convert(output_filename=output)

    modules = Patch(output).voice.modules
    seed = next(m for m in modules if m.type.shortnm == "ConstSwT")
    assert set(seed.params.Lev.variations) == {45}
    assert set(seed.params.On.variations) == {1}
    clock = next(m for m in modules if m.type.shortnm == "RndClkB")
    driver = clock.inputs.Seed.net.output.module
    if connected:
        assert driver.inputs.In4.net.output.module is seed
    else:
        assert driver is seed
