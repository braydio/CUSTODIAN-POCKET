"""Unit contract for general dense-run ingestion (synthetic, not native evidence)."""
import tempfile
import unittest
from pathlib import Path
import ingest_run as i
import observation_contract as c


class IngestTests(unittest.TestCase):
    def test_arbitrary_valid_schedule(self):
        self.assertEqual(i.schedule([dict(label="new_lane",frames=2,mask=16),dict(label="idle",frames=1,mask=0)]),
                         [dict(label="new_lane",mask=16)]*2+[dict(label="idle",mask=0)])

    def test_invalid_schedule(self):
        for steps in ([],[dict(label="../x",frames=1,mask=0)],[dict(label="x",frames=1,mask=48)],
                      [dict(label="x",frames=True,mask=0)],[dict(label="x",frames=3600,mask=0),dict(label="y",frames=497,mask=0)],
                      [dict(label="x",frames=1,mask=0)]*2):
            with self.subTest(steps=steps),self.assertRaises(ValueError): i.schedule(steps)

    def manifest(self):
        return dict(telemetry_sampling="every_frame",telemetry_schema_sha256=c.SCHEMAS["core"],
                    engine_sha256=i.ENGINES["core"],base_engine_sha256=i.BASE)

    def test_core_and_extended_capabilities(self):
        m=self.manifest();self.assertEqual(i.capabilities(m),("core",None))
        m.update(telemetry_profile="infrastructure",telemetry_schema_sha256=c.SCHEMAS["infrastructure"],
                 engine_sha256=i.ENGINES["transfer"],scalar_engine_sha256=i.ENGINES["infrastructure"],tile_schema_sha256=c.SCHEMAS["transfer"])
        self.assertEqual(i.capabilities(m),("infrastructure","transfer"))

    def test_unsupported_capability_combinations(self):
        for bad in (dict(telemetry_profile="future"),dict(telemetry_sampling="checkpoint"),
                    dict(engine_sha256="0"*64),dict(tile_schema_sha256=c.SCHEMAS["transfer"]),
                    dict(telemetry_profile="infrastructure",tile_schema_sha256="x",patrol_schema_sha256="y")):
            with self.subTest(bad=bad),self.assertRaises(ValueError): i.capabilities({**self.manifest(),**bad})

    def test_exact_progress_and_cleanup(self):
        p=dict(status="EXITED",returncode=0,protocol_version=2,reaped=True,cleanup_marker=True,signals=[],
               protocol_output="PT1_PROGRESS boot 0\nPT1_PROGRESS replay 0\nPT1_PROGRESS replay 30\nPT1_PROGRESS replay 31\nPT1_CLEANUP complete\n",
               heartbeat_count=4,last_progress=dict(phase="replay",frames=31))
        i.protocol(p,0,31)
        for bad in (dict(cleanup_marker=False),dict(heartbeat_count=3),dict(protocol_output=p["protocol_output"].replace("replay 30\n","replay 29\n"))):
            with self.subTest(bad=bad),self.assertRaises(ValueError): i.protocol({**p,**bad},0,31)

    def test_raw_extension_event_no_attribution(self):
        before=dict.fromkeys(c.PATROL_FIELDS,0);before.update(emulator_frame=660)
        after={**before,"alert":120,"emulator_frame":661}
        events=i.extension_events([before,after],[dict(label="approach",mask=16)],"patrol")
        self.assertEqual(events,[dict(kind="sampled_extension_change",interpretation="raw_not_causal",extension="patrol",field="alert",relative_frame=1,emulator_frame=661,action="approach",previous=0,observed=120)])
        self.assertEqual(i.extension_events(None,[],None),[])

    def test_artifact_bounds_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"a").write_bytes(b"abc");(root/"b").symlink_to(root/"a")
            self.assertEqual(i.read(root,"a",3),b"abc")
            for name,limit in (("a",2),("b",3)):
                with self.assertRaises(ValueError): i.read(root,name,limit)

if __name__=="__main__":
    unittest.main()
