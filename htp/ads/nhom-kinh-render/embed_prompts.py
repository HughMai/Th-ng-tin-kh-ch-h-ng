"""Write each finished file's provenance (prompt + what was done afterwards) into the JPEG itself,
from the origins*.json that finish_nk.py and finish_scene.py leave next to this script."""
import glob, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = "C:/Users/mth97/Enki/.claude/skills/impeccable/scripts/impeccable.cmd"

bad = 0
for f in glob.glob(os.path.join(HERE, "origins*.json")):
    for path, why in json.load(open(f, encoding="utf-8")).items():
        with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as t:
            t.write(why)
        r = subprocess.run([CLI, "embed-prompt", path, "--prompt-file", t.name], capture_output=True, text=True)
        os.unlink(t.name)
        if r.returncode:
            bad += 1
            print("FAIL", path, (r.stderr or r.stdout)[:200])
print("done,", bad, "failed")
sys.exit(1 if bad else 0)
