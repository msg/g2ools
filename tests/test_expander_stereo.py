from pathlib import Path

from nord.g2.file import Patch
from nord.nm2g2 import PatchConverter


def test_expander_detects_both_program_inputs(tmp_path):
    source = str(Path(__file__).with_name("testaudio.pch"))
    output = str(tmp_path / "audio.pch2")
    PatchConverter(source).convert(output_filename=output)
    modules = Patch(output).voice.modules
    selector = next(m for m in modules if m.type.shortnm == "Sw2-1" and m.name.startswith("Expander"))
    peak = selector.inputs.In1.net.output
    assert peak.module.type.shortnm == "MinMax"
    assert peak is peak.module.outputs.Max
    for name, socket in [("Left", peak.module.inputs.A), ("Right", peak.module.inputs.B)]:
        gain = next(m for m in modules if m.name == name and m.type.shortnm == "LevMult")
        rect = socket.net.output.module
        assert rect.type.shortnm == "Rect"
        assert set(rect.params.Mode.variations) == {2}
        assert set(rect.params.Active.variations) == {1}
        assert rect.inputs.In.net is gain.inputs.In.net
    assert selector.inputs.In2.net.output is not peak


def test_expander_right_only_uses_existing_signal(tmp_path):
    source = Path(__file__).with_name("testaudio.pch").read_text()
    path = tmp_path / "right.pch"
    path.write_text(source.replace("0 18 0 0 14 0 0", ""))
    output = str(tmp_path / "right.pch2")
    PatchConverter(str(path)).convert(output_filename=output)
    modules = Patch(output).voice.modules
    selector = next(m for m in modules if m.type.shortnm == "Sw2-1" and m.name.startswith("Expander"))
    right = next(m for m in modules if m.type.shortnm == "LevMult" and m.name == "Right")
    assert selector.inputs.In1.net is right.inputs.In.net
    assert selector.inputs.In1.net.output is not None
