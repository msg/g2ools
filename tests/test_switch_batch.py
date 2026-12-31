from pathlib import Path

from nord.g2.file import Patch
from nord.nm2g2 import PatchConverter


def test_mixer_conversion_preserves_next_switch_selection(tmp_path):
    source = Path(__file__).with_name("testmixer.pch").read_text()
    plain = source.replace("9 79 6 2 127 86 53 127", "9 79 6 2 127 127 127 127")

    def convert(name, text):
        path = tmp_path / (name + ".pch")
        path.write_text(text)
        output = str(path.with_suffix(".pch2"))
        PatchConverter(str(path)).convert(output_filename=output)
        return next(m for m in Patch(output).voice.modules if m.name == "4-1Switch1")

    mixer = convert("scaled", source)
    assert mixer.type.shortnm == "Mix4-1C"
    assert set(mixer.params.On3.variations) == {1}
    switch = convert("plain", plain)
    assert switch.type.shortnm == "Sw4-1"
    assert set(switch.params.Sel.variations) == {2}
