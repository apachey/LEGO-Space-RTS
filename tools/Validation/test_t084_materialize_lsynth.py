#!/usr/bin/env python3
"""Regression for evidenced LSynth control-point materialization."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import t084_materialize_lsynth as flex


class MaterializeLSynth(unittest.TestCase):
    def test_flex_system_sweep_is_closed_and_rejects_bone_disagreement(self):
        bones = [{"matrix": [[1,0,0,x], [0,1,0,0], [0,0,1,0], [0,0,0,1]]}
                 for x in (0, .4)]
        part = {"id": "part:1", "design_id": "55668", "bones": bones}
        controls = [f"1 14 {x} 0 0 1 0 0 0 1 0 0 0 1 ls01.dat\n" for x in (0, 10)]
        with patch.object(flex, "profile_for", return_value={"segments":1,
                          "length_ldu":10,"ldraw":"76260.dat"}):
            rows, evidence = flex.flex_system_rows(controls, part, Path("/unused"), "14")
            self.assertEqual(evidence["surface_quads"], 64)
            self.assertEqual(len(rows), 65)
            self.assertEqual(rows[0], "0 BFC CERTIFY CCW\n")
            self.assertTrue(all(r.startswith("4 14 ") for r in rows[1:]))
            self.assertNotIn("ls01.dat", "".join(rows))
            with self.assertRaisesRegex(ValueError, "disagree with source Bones"):
                flex.flex_system_rows([controls[0], controls[1].replace(" 10 ", " 11 ")],
                                      part, Path("/unused"), "14")

    @staticmethod
    def hose_fixture():
        # Source Bone arclength: 31.875 + 55*5.75 + 31.875 = 380 LDU.
        positions = [0.0, 31.875] + [31.875+5.75*i for i in range(1, 56)] + [380.0]
        bones = [{"matrix": [[1,0,0,p/25], [0,1,0,0], [0,0,1,0], [0,0,0,1]]} for p in positions]
        constraint = lambda p, color: f"1 {color} {p} 0 0 0 -1 0 1 0 0 0 0 1 ls01.dat\n"
        controls = [constraint(p, "2" if i == 0 else "25") for i, p in enumerate(positions[:-1])]
        section = lambda x, name: f"1 16 {x} 0 0 0 -1 0 1 0 0 0 0 1 {name}\n"
        official = section(0,"57539k01.dat") + "".join(section(13.4+5.8*i,"57539k02.dat") for i in range(55)) + section(340,"57539k01.dat")
        return positions, bones, controls, official

    def test_hose_uses_official_section_count_and_measured_bone_curve(self):
        _, bones, controls, official = self.hose_fixture()
        rows, evidence = flex.hose_section_rows(controls, {"bones": bones}, official)
        self.assertEqual(evidence["official_section_count"], 57)
        self.assertEqual([flex.row(x)[3] for x in rows].count("57539k02.dat"), 55)
        self.assertAlmostEqual(flex.row(rows[0])[1][0], 20, places=4)
        self.assertAlmostEqual(flex.row(rows[1])[1][0], 33.4, places=4)
        self.assertAlmostEqual(flex.row(rows[-1])[1][0], 360, places=4)

    def test_chain_uses_21_official_links_without_ls01(self):
        row = lambda i: f"1 6 {i*12.8} 0 0 0 -1 0 1 0 0 0 0 1 ls01.dat\n"
        constraints = [row(i) for i in range(21)]
        section = lambda n: f"1 16 0 0 0 1 0 0 0 1 0 0 0 1 {n}\n"
        official = section("60169k01.dat") + section("60169k02.dat")*21 + section("60169k01.dat")
        rows, evidence = flex.chain_section_rows(constraints, official)
        self.assertEqual(len(rows), 21)
        self.assertEqual(evidence["official_section_count"], 23)
        self.assertTrue(all("60169k02.dat" in r and "ls01" not in r for r in rows))

    def test_end_to_end_preserves_hose_color_and_source_provenance(self):
        positions, _, controls, official = self.hose_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lxf = root / "source.lxf"
            bones = "".join(f'<Bone refID="{i}" transformation="1,0,0,0,1,0,0,0,1,{p/25},0,0"/>' for i,p in enumerate(positions))
            xml = f'<LXFML><Bricks><Brick refID="1"><Part refID="1" designID="57539" materials="25">{bones}</Part></Brick></Bricks></LXFML>'
            with zipfile.ZipFile(lxf,"w") as z:z.writestr("IMAGE100.LXFML",xml)
            raw = root / "model.mpd"
            raw.write_text("0 FILE model.mpd\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 model_flexible_0\n\n0 FILE model_flexible_0\n0 SYNTH BEGIN HOSE_FLEXIBLE_19L 25\n" + "".join(controls) + "0 SYNTH END\n")
            (root / "model-provenance.json").write_text(json.dumps([{"ref":"1","rows":[x.strip() for x in controls]}]))
            official_root = root / "official"; (official_root / "parts").mkdir(parents=True)
            (official_root / "parts/57539.dat").write_text(official)
            output = root / "derived.mpd"
            flex.materialize(raw,lxf,official_root,output)
            text = output.read_text()
            self.assertNotIn("ls01.dat",text)
            self.assertEqual(text.count("57539k01.dat"),2)
            self.assertEqual(text.count("57539k02.dat"),55)
            self.assertIn("1 25 20.00000000",text)
            self.assertNotIn("2516",text)
            self.assertIn("DIAGNOSTIC_ONLY",text)


if __name__ == "__main__":
    unittest.main()
