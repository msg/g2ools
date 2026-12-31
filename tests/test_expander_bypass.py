from pathlib import Path

import pytest

from nord.g2.file import Patch
from nord.nm2g2 import PatchConverter


@pytest.mark.parametrize("bypassed", [0, 1])
def test_expander_bypass_preserves_both_channels(tmp_path, bypassed):
    source = Path(__file__).with_name("testaudio.pch").read_text()
    row = "18 105 9 0 20 24 20 0 0 0 0 0"
    path = tmp_path / "audio.pch"
    path.write_text(source.replace(row, row[:-1] + str(bypassed)))
    output = str(tmp_path / "audio.pch2")
    PatchConverter(str(path)).convert(output_filename=output)

    modules = Patch(output).voice.modules
    gains = [m for m in modules if m.type.shortnm == "LevMult" and m.name in ("Left", "Right")]
    assert len(gains) == 2
    driver = gains[0].inputs.Mod.net.output.module
    assert gains[1].inputs.Mod.net.output.module is driver
    if not bypassed:
        assert driver.type.shortnm == "ShpExp"
        return
    assert driver.type.shortnm == "Sw2-1"
    assert set(driver.params.Sel.variations) == {1}
    assert driver.inputs.In1.net.output.module.type.shortnm == "ShpExp"
    unity = driver.inputs.In2.net.output.module
    assert unity.type.shortnm == "ConstSwT"
    assert set(unity.params.On.variations) == {1}
    assert set(unity.params.BipUni.variations) == {1}
    assert set(unity.params.Lev.variations) == {127}
