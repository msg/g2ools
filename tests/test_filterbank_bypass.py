from pathlib import Path

from nord.g2.file import Patch
from nord.nm2g2 import PatchConverter


def test_filterbank_bypass_cc(tmp_path):
    source = Path(__file__).with_name("testfilter.pch").read_text()
    path = tmp_path / "filter.pch"
    path.write_text(source + "\n[CtrlMapDump]\n1 15 14 14\n[/CtrlMapDump]\n")
    output = str(tmp_path / "filter.pch2")
    PatchConverter(str(path)).convert(output_filename=output)

    patch = Patch(output)
    cc = next(c for c in patch.ctrls if c.midicc == 14)
    switch = cc.param.module
    assert switch.type.shortnm == "Sw2-1"
    assert cc.param is switch.params.Sel
    assert set(cc.param.variations) == {0}
    assert switch.inputs.In1.net.output.module.type.shortnm == "Mix1-1A"
    dry = switch.inputs.In2.net
    assert dry.output.module.type.shortnm == "EqPeak"
    assert any(i.module.type.shortnm == "LevAmp" for i in dry.inputs)
    assert switch.outputs.Out.net.inputs


def test_saved_filterbank_bypass_without_assignment(tmp_path):
    source = Path(__file__).with_name("testfilter.pch").read_text()
    row = "15 32 15 " + "127 " * 14 + "0"
    path = tmp_path / "filter.pch"
    path.write_text(source.replace(row, row[:-1] + "1"))
    output = str(tmp_path / "filter.pch2")
    PatchConverter(str(path)).convert(output_filename=output)
    modules = Patch(output).voice.modules
    switch = next(m for m in modules if m.name == "Bypass" and m.type.shortnm == "Sw2-1")
    assert set(switch.params.Sel.variations) == {1}
    assert switch.params.Sel.labels == ["On", "Bypass"]
    assert switch.inputs.In2.net.output.module.type.shortnm == "EqPeak"
