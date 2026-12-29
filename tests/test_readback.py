"""Unit test: readback ignores export noise and still sees real changes. Run: sae's python -m unittest"""
import re, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "skill/salem-ai-editor/scripts"))
from sae.native import projects

X = """<fcpxml><resources><format id="r1" name="F" width="1920" height="1080"/><effect id="r2" name="Basic Title" uid="T"/>
<asset id="r3" name="a"><media-rep src="file:///a.mov"/></asset></resources><library><event name="E"><project name="P"><sequence format="r1" duration="4s"><spine>
<asset-clip ref="r3" name="a" offset="0s" duration="4s"><adjust-volume amount="-3dB"/><title ref="r2" name="t" offset="1s" duration="2s"><text><text-style ref="ts1">مرحبا</text-style></text>
<text-style-def id="ts1"><text-style font="Damascus" fontSize="44"/></text-style-def></title>
<marker start="1s" value="A"/><marker start="1s" value="B"/></asset-clip></spine></sequence></project></event></library></fcpxml>"""


def read(xml):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "x.fcpxml"; p.write_text(xml, "utf-8"); return projects(p)["E / P"]["raw"]


class Readback(unittest.TestCase):
    def test_noise_is_ignored(self):
        y = re.sub(r'"ts1"', '"ts40"', X).replace('"r3"', '"r9"').replace('"r2"', '"r7"')
        y = y.replace('<marker start="1s" value="A"/><marker start="1s" value="B"/>', '<marker start="1s" value="B"/><marker start="1s" value="A"/>')
        self.assertEqual(read(X), read(y))

    def test_real_changes_are_seen(self):
        for a, b in (("-3dB", "-4dB"), ("مرحبا", "أهلا"), ('fontSize="44"', 'fontSize="50"'), ('value="A"', 'value="C"'), ('duration="2s"', 'duration="3s"'), ("a.mov", "b.mov"), ('font="Damascus"', 'font="Geeza Pro"')):
            self.assertNotEqual(read(X), read(X.replace(a, b)), a)


if __name__ == "__main__": unittest.main()
