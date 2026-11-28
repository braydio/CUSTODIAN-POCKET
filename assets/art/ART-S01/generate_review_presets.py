"""Generate unrendered ART-S01 review scenes from the supplied capture ZIP.
Usage: python generate_review_presets.py ART-S01-Scene-Composer-Captures.zip output_directory
Requires Python 3 standard library only. Place generated scenes beside original assets/.
"""
import copy, json, math, sys, zipfile
from pathlib import Path

source, output = map(Path, sys.argv[1:])
output.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(source) as z:
    plant = json.loads(z.read("S01-001-Vehicle-Assembly-Plant-scene.json"))
    warehouse = json.loads(z.read("S01-002-Munitions-Warehouse-scene.json"))
    workshop = json.loads(z.read("S01-003-Maintenance-Workshop-scene.json"))

def camera(scene, elevation, yaw):
    c = scene["camera"]
    t = c["target"]
    distance = math.dist(c["position"], t)
    e, a = map(math.radians, (elevation, yaw))
    back = (math.cos(e)*math.sin(a), math.sin(e), math.cos(e)*math.cos(a))
    c["position"] = [v+distance*b for v,b in zip(t,back)]
    se, ce = math.sin(e/2), math.cos(e/2)
    sa, ca = math.sin(a/2), math.cos(a/2)
    c["quaternion"] = [-se*ca, sa*ce, sa*se, ca*ce]

def save(name, scene):
    (output/name).write_text(json.dumps(scene, indent=2)+"\n")

for e,a in [(55,0),(65,0),(65,15),(75,0)]:
    d = copy.deepcopy(plant)
    camera(d,e,a)
    save(f"plant-camera-{e}e-{a}y.json",d)

for prefix, scene in [("plant",plant),("workshop",workshop),("warehouse",warehouse)]:
    d = copy.deepcopy(scene)
    camera(d,65,0)
    d["settings"]["ambient"] = 0.10
    for light in d["cinematic"]["lights"]:
        if light["id"] == "fill": light.update(power=110,color="#d8e4ed")
        if light["id"] == "rim": light.update(power=100,color="#b1c7cd")
    if prefix == "warehouse":
        d["assets"] = [a for a in d["assets"] if a["id"] == "warehouse"]
    save(f"{prefix}-65e-0y-lighting-test.json",d)

d = copy.deepcopy(warehouse)
d["assets"] = [a for a in d["assets"] if a["id"] == "warehouse"]
save("warehouse-isolated-original-camera.json",d)
