"""Unit-level contract tests; immutable archive integration is a separate gate."""
import tempfile
import unittest
from pathlib import Path
import observation_contract as c


class ContractTests(unittest.TestCase):
    def row(self):
        return dict(checkpoint="000_initial",relative_frame=0,emulator_frame=660,
                    **{f:0 for k,fs in c.GROUPS.items() if k!="infrastructure" for f in fs})

    def test_missing_groups_are_unknown_not_zero(self):
        r=c.observation(self.row(),None)
        for name in ("infrastructure","structures","hostiles"):
            self.assertEqual(r["groups"][name],{"availability":"not_sampled","values":None})
        self.assertEqual(r["groups"]["inventory"]["values"]["scrap"],0)
        self.assertIsNone(r["input"])

    def test_raw_cache_zero_remains_raw(self):
        row=self.row(); row.update(dict.fromkeys(c.GROUPS["infrastructure"],0))
        r=c.observation(row,{"label":"place_solar","mask":1})
        self.assertEqual(r["groups"]["infrastructure"]["values"]["active_count"],0)
        self.assertEqual(r["consistency"],"raw_frame_end_not_atomic")
        self.assertNotIn("retrospective_facts",r)

    def test_fixed_cell_values_and_no_carry_forward(self):
        tile={t+"_"+f:0 for t in c.TILES for f in c.TILE_FIELDS}
        tile["west_belt_item"]=5
        first=c.observation(self.row(),None,tile=tile)
        self.assertEqual(first["groups"]["structures"]["values"]["west"],{"cell":[32,93],"raw":dict.fromkeys(c.TILE_FIELDS,0)|{"belt_item":5}})
        self.assertIsNone(c.observation(self.row(),None)["groups"]["structures"]["values"])

    def test_slot_is_privileged_not_durable_identity(self):
        r=c.observation(self.row(),None,patrol=dict.fromkeys(c.PATROL_FIELDS,0))
        self.assertEqual(r["access"],"privileged_diagnostic_only")
        self.assertEqual(list(r["groups"]["hostiles"]["values"]),["slot_0"])
        self.assertNotIn("entity_id",r["groups"]["hostiles"]["values"]["slot_0"])

    def test_parse_signed_and_zero(self):
        self.assertEqual(c.parse_rows(b"checkpoint,relative_frame,x\ninitial,0,-1\n",("checkpoint","relative_frame","x")),[{"checkpoint":"initial","relative_frame":0,"x":-1}])

    def test_parse_refuses_missing_duplicate_or_extra_columns(self):
        for raw in (b"x,x\n1,2\n",b"x,y\n1\n",b"x,y\n1,2,3\n",b"x,z\n1,2\n"):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                c.parse_rows(raw,("x","y"))

    def test_unapproved_archive_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.zip";p.write_bytes(b"not accepted")
            with self.assertRaisesRegex(ValueError,"unapproved archive"):
                c.normalize("patrol",p)
            with self.assertRaisesRegex(ValueError,"unsupported case"):
                c.normalize("unknown",p)


if __name__=="__main__":
    unittest.main()
