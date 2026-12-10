"""Flash fixtures: offline safety and provenance checks, no emulator."""
import json
from pathlib import Path
import tempfile
import unittest
import uuid
import os
import pt1
from flash_fixture import (BLANK, CONTROL_ROM, FLASH_SIZE, NAME, prepare_fixture,
                           read_fixture, source_fixture, inspect_fixture)

class FixtureTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
    def run_dir(self):
        p=self.root/("pt1-"+uuid.uuid4().hex)
        p.mkdir()
        return p
    def manifest(self,run):
        return {"rom_sha256":CONTROL_ROM,"rom":run.name+".gba"}
    def saved(self):
        run=self.run_dir()
        p,_,initial=prepare_fixture(run,self.manifest(run))
        p.write_bytes(b"\x01"+BLANK[1:])
        flash=inspect_fixture(p,None,initial,{"output":"PT1_FLASH1M ready\n"})
        (run/"runner-report.json").write_text(json.dumps({
            "termination":"COMPLETED","status":"REPLAY_EVIDENCE_COMPLETE",
            "gameplay_acceptance":"NOT_ASSESSED","flash_fixture":flash}))
        return run,p
    def test_blank_and_exclusive_creation(self):
        run=self.run_dir()
        path,source,initial=prepare_fixture(run,self.manifest(run))
        self.assertEqual(path.read_bytes(),BLANK)
        self.assertIsNone(source)
        self.assertEqual(initial,pt1.sha(BLANK))
        self.assertEqual(json.loads((run/"manifest.json").read_text())["initial_save_sha256"],initial)
        with self.assertRaises(FileExistsError):
            prepare_fixture(run,self.manifest(run))
    def test_wrong_rom_rejected(self):
        run=self.run_dir()
        with self.assertRaises(ValueError):
            prepare_fixture(run,{"rom_sha256":"wrong"})
        self.assertFalse((run/NAME).exists())
    def test_cold_copy_is_independent(self):
        prior,src=self.saved()
        run=self.run_dir()
        path,source,initial=prepare_fixture(run,self.manifest(run),prior)
        self.assertEqual(source,src)
        self.assertEqual(path.read_bytes(),src.read_bytes())
        self.assertNotEqual(path.stat().st_ino,src.stat().st_ino)
        path.write_bytes(BLANK)
        r=inspect_fixture(path,source,initial,{"output":"PT1_FLASH1M ready\n"})
        self.assertTrue(r["source_unchanged"] and r["changed"] and r["valid_size"])
        self.assertNotEqual(src.read_bytes(),BLANK)
    def test_refuse_changed_or_unmanaged_source(self):
        prior,src=self.saved()
        src.write_bytes(b"\x02"+BLANK[1:])
        with self.assertRaises(ValueError):
            source_fixture(prior)
        with self.assertRaises(ValueError):
            source_fixture(self.root)
    def test_refuse_link_and_wrong_size(self):
        p=self.root/"raw"; p.write_bytes(BLANK)
        link=self.root/"link"; link.symlink_to(p)
        with self.assertRaises(ValueError):
            read_fixture(link)
        link.unlink()
        os.link(p,link)
        with self.assertRaises(ValueError):
            read_fixture(p)
        link.unlink()
        p.write_bytes(b"x")
        with self.assertRaises(ValueError):
            read_fixture(p)
    def test_missing_marker_and_modified_source_detected(self):
        prior,src=self.saved()
        run=self.run_dir()
        path,source,initial=prepare_fixture(run,self.manifest(run),prior)
        src.write_bytes(BLANK)
        r=inspect_fixture(path,source,initial,{"output":"no marker"})
        self.assertFalse(r["ready"])
        self.assertFalse(r["source_unchanged"])

if __name__=="__main__":
    unittest.main()
