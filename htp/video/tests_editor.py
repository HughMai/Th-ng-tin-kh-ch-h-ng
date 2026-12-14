"""Run with python htp/video/tests_editor.py (or pytest). Renders small synthetic media, ~1 min."""
import json, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import editor
import cleanup
import numpy as np

MELT = Path.home() / "AppData" / "Local" / "Programs" / "Shotcut" / "melt.exe"   # checked only where Shotcut is installed


def photo(path, size, color):
    Image.new("RGB", size, color).save(path)
    return path


def probe(path):
    return json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                                      "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout)


def test_fit_crops_a_little_or_keeps_whole():
    red = Image.new("RGB", (900, 1200), (255, 0, 0))                    # 3:4
    assert editor.fit(red, (1080, 1350)).getpixel((0, 0)) == (255, 0, 0)        # 4:5 costs 6%: crop
    assert editor.fit(red, (1080, 1920)).getpixel((0, 0))[0] < 200              # 9:16 costs 25%: whole on a dim blur
    assert editor.fit(red, (1080, 1350), max_loss=0).getpixel((0, 0))[0] < 200  # pairs are never cropped


def test_compare_picks_layout_inside_feed_window(tmp_path):
    for size, across in (((960, 1280), True), ((1280, 960), False), ((1000, 1000), True)):
        b = photo(tmp_path / f"b{size[0]}.jpg", size, (200, 60, 60))
        a = photo(tmp_path / f"a{size[0]}.jpg", size, (60, 200, 60))
        editor.main(["compare", str(b), str(a)])
        out = Image.open(tmp_path / "_editor" / f"truoc-sau-{b.stem}-{a.stem}.jpg")
        assert (out.width > out.height) == across, size
        assert 0.79 <= out.width / out.height <= 1.92, (size, out.size)


def test_edit_sizes_and_refuses_editor_copies(tmp_path):
    p = photo(tmp_path / "p.jpg", (960, 1280), (90, 120, 150))
    editor.main(["edit", str(p), "--rotate", "2", "--crop", "0,0,1,0.9", "--blur", "0.1,0.1,0.3,0.2", "--size", "4x5"])
    out = Image.open(tmp_path / "_editor" / "p-4x5.jpg")
    assert out.size == (1080, 1350) and not out.getexif()
    assert sum(out.getpixel((0, 0))) > 100, "rotation left an empty corner"
    try:
        editor.main(["edit", str(tmp_path / "_editor" / "p-4x5.jpg")])
        raise AssertionError("edited an editor copy")
    except SystemExit as e:
        assert "original" in str(e)


def test_reel_timeline_and_sheets(tmp_path):
    photo(tmp_path / "b.jpg", (960, 1280), (150, 120, 90))
    photo(tmp_path / "a.jpg", (960, 1280), (90, 140, 110))
    photo(tmp_path / "p.jpg", (1280, 960), (120, 120, 160))
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=3", str(tmp_path / "v.mp4")], check=True)
    spec = tmp_path / "reel.json"
    spec.write_text(json.dumps({"music": "auto", "pace": {"end": 3},              # pinned: Hughie's style file may change
                                "shots": [{"pair": ["b.jpg", "a.jpg"], "dur": 2, "text": ["Cửa cuốn Úc"]},
                                          {"photo": "p.jpg", "dur": 1.2},
                                          {"video": "v.mp4", "start": 1, "dur": 9}]}), encoding="utf-8")
    editor.main(["reel", str(spec)])
    info = probe(tmp_path / "reel.mp4")
    # pair 2 + photo 1 (1.2 snaps to the beat) + video 2 (all that's left after start) + end card 3
    assert abs(float(info["format"]["duration"]) - 8) < 0.15, info["format"]
    assert {s["codec_type"] for s in info["streams"]} == {"video", "audio"}
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"]) == (1080, 1920)
    vol = subprocess.run(["ffmpeg", "-i", str(tmp_path / "reel.mp4"), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    assert float(vol.split("mean_volume:")[1].split("dB")[0]) > -35, "music is missing"
    editor.main(["sheet", str(tmp_path)])
    editor.main(["sheet", "--frames", str(tmp_path / "reel.mp4")])
    assert (tmp_path / "_editor" / "sheet-1.jpg").exists() and (tmp_path / "_editor" / "reel-frames.jpg").exists()


def test_clean_compare_and_clean_reel(tmp_path):
    b = photo(tmp_path / "b.jpg", (960, 1280), (200, 60, 60))
    a = photo(tmp_path / "a.jpg", (960, 1280), (60, 200, 60))
    editor.main(["compare", "--clean", str(b), str(a)])
    out = Image.open(tmp_path / "_editor" / "truoc-sau-b-a.jpg")
    assert out.height == 1280 and out.width > 1920, out.size      # no footer bar added
    spec = tmp_path / "clean.json"
    spec.write_text(json.dumps({"clean": True, "music": "none", "shots": [{"pair": ["b.jpg", "a.jpg"], "dur": 2},
                                                         {"photo": "a.jpg", "dur": 1.5, "cta": True}]}), encoding="utf-8")
    editor.main(["reel", str(spec)])
    info = probe(tmp_path / "clean.mp4")
    assert abs(float(info["format"]["duration"]) - 3.5) < 0.15, info["format"] # in-clip CTA, no extra end card


def test_reel_kit_is_a_shotcut_project(tmp_path):
    photo(tmp_path / "b.jpg", (960, 1280), (150, 120, 90))
    photo(tmp_path / "a.jpg", (960, 1280), (90, 140, 110))
    photo(tmp_path / "p.jpg", (1080, 1920), (40, 90, 160))           # 9:16 fills the frame: line fractions map straight
    spec = tmp_path / "job.json"
    spec.write_text(json.dumps({"music": "auto", "pace": {"end": 2},
                                "shots": [{"pair": ["b.jpg", "a.jpg"], "dur": 2, "text": ["Cửa kéo"]},
                                          {"photo": "p.jpg", "dur": 1, "lines": [[0.1, 0.75, 0.9, 0.75, "11,65 m"]]}]}),
                    encoding="utf-8")
    editor.main(["reel", str(spec)])
    kit = tmp_path / "job-kit"
    for name in ("01.mp4", "02.mp4", "end.mp4", "01-text.png", "01-truoc.png", "01-sau.png", "02-line-1.png", "music.wav"):
        assert (kit / name).exists(), name
    root = ET.parse(kit / "job.mlt").getroot()
    lists = {p.get("id"): p for p in root.iter("playlist")}
    span = lambda e: int(e.get("out")) - int(e.get("in")) + 1
    assert sum(span(e) for e in lists["V1"].iter("entry")) == 150                       # 2 + 1 + 2 s at 30 fps
    assert len([e for k, p in lists.items() if k[0] == "V" and k != "V1" for e in p.iter("entry")]) == 4
    assert root.find("tractor").findall("track")[-1].get("producer") == "A1"
    for video in [tmp_path / "job.mp4"] + ([tmp_path / "melt.mp4"] if MELT.exists() else []):
        if video.name == "melt.mp4":                      # Shotcut's own engine plays the project like the mp4
            subprocess.run([str(MELT), "-silent", str(kit / "job.mlt"), "-consumer", f"avformat:{video}",
                            "vcodec=libx264", "preset=veryfast"], check=True, capture_output=True)
        im = editor.frame(video, 2.5)                     # the photo shot
        assert im.getpixel((150, 1440))[0] > 200 and im.getpixel((150, 1440))[2] < 90, (video.name, "size line")
        assert max(abs(x - y) for x, y in zip(im.getpixel((1000, 200)), (40, 90, 160))) < 8, (video.name, "colour shift")
    project = kit / "job.mlt"                             # once Hughie saves it in Shotcut, a rerun must not overwrite it
    project.write_text(project.read_text(encoding="utf-8").replace("<mlt ", '<mlt title="Shotcut version 26.11.15" ', 1),
                       encoding="utf-8")
    try:
        editor.main(["reel", str(spec)])
        raise AssertionError("overwrote a project saved in Shotcut")
    except SystemExit as e:
        assert "Shotcut" in str(e)


def test_motion_film_is_editable_and_unsigned(tmp_path):
    if not shutil.which("om"):                            # huashu-motion is installed on Hughie's PC only
        print("skip: om not installed")
        return
    photo(tmp_path / "b.jpg", (960, 1280), (150, 120, 90))
    photo(tmp_path / "a.jpg", (960, 1280), (90, 140, 110))
    photo(tmp_path / "p.jpg", (1080, 1920), (40, 90, 160))
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=3", str(tmp_path / "v.mp4")], check=True)
    spec = tmp_path / "job.json"
    spec.write_text(json.dumps({"music": "none", "pace": {"end": 2},
                                "shots": [{"pair": ["b.jpg", "a.jpg"], "dur": 2, "text": ["Cửa kéo"]},
                                          {"photo": "p.jpg", "dur": 1, "lines": [[0.1, 0.75, 0.9, 0.75, "11,65 m"]]},
                                          {"video": "v.mp4", "dur": 1}]}), encoding="utf-8")
    editor.main(["motion", str(spec)])
    d = tmp_path / "job-motion"
    html = (d / "index.html").read_text(encoding="utf-8")
    assert 'data-om-signature="off"' in html and "Made with" not in html
    attr = html.split("data-composition-variables='")[1].split("'")[0].replace("&#39;", "'").replace("&amp;", "&")
    V = {x["id"]: x for x in json.loads(attr)}
    assert (V["t1a"]["default"], V["l2_1"]["default"], V["phone1"]["default"]) == ("Cửa kéo", "11,65 m", "0974 387 181")
    assert V["d3"]["max"] == 3 and V["endHold"]["default"] == 2   # a clip can be held up to 2 s longer in the studio
    assert "b.jpg" in (d / "materials.md").read_text(encoding="utf-8")
    film = next((d / "out").glob("*.mp4"))
    assert abs(float(probe(film)["format"]["duration"]) - 6) < 0.1    # pair 2 + photo 1 + clip 1 + end card 2
    near = lambda px, rgb: max(abs(x - y) for x, y in zip(px, rgb)) < 12
    assert near(editor.frame(film, 0).getpixel((540, 1600)), (150, 120, 90)), "frame 0, the feed cover, is not the before"
    im = editor.frame(film, 2.7)                          # the photo, 0.7 s into its 5 % push
    assert im.getpixel((292, 1457))[0] > 200 and im.getpixel((292, 1457))[2] < 90, "size line"
    assert near(im.getpixel((1000, 200)), (40, 90, 160)), "colour shift"
    end = editor.frame(film, 5.9).convert("L")            # no "Made with huashu-motion" in any corner of the end card
    for box in ((0, 0, 330, 140), (750, 0, 1080, 140), (0, 1780, 330, 1920), (750, 1780, 1080, 1920)):
        assert end.crop(box).getextrema()[1] < 90, box
    (d / "index.html").write_text(html + "<!-- changed in the studio -->", encoding="utf-8")
    try:
        editor.main(["motion", str(spec), "--no-render"])
        raise AssertionError("overwrote a film changed in the studio")
    except SystemExit as e:
        assert "studio" in str(e)


def test_cleanup_and_original_audio(tmp_path):
    # Stand-ins for the camera take and the Flow download. Their pictures and sound differ.
    def clip(name, frequency, color, seconds):
        path = tmp_path / name
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s=180x320:r=30",
                        "-f", "lavfi", "-i", f"sine=frequency={frequency}:sample_rate=48000",
                        "-t", str(seconds), "-c:v", "libx264", "-c:a", "aac", str(path)], check=True)
        return path

    def frequency(path):
        pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", "0.6", "-i", str(path),
                                       "-t", "0.5", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"])
        samples = np.frombuffer(pcm, dtype="<i2")
        return np.abs(np.fft.rfft(samples)).argmax() * 48000 / len(samples)

    source = clip("door.mp4", 440, "blue", 1.8)
    original_hash = cleanup.sha256(source)
    shot = cleanup.prepare(source, "operation", remove="bucket on left")
    assert "bucket on left" in (shot / "prompt.txt").read_text(encoding="utf-8")
    try:
        cleanup.select([shot])
        raise AssertionError("unreceived removal was accepted")
    except ValueError as error:
        assert "Receive" in str(error)
    try:
        cleanup.receive(shot, clip("short.mp4", 880, "red", 1.0), "flow-omni")
        raise AssertionError("retimed edit was accepted")
    except ValueError as error:
        assert "Duration" in str(error)
    clean = cleanup.receive(shot, clip("edit.mp4", 880, "red", 1.8), "flow-omni")
    assert abs(frequency(clean) - 440) < 3
    assert cleanup.sha256(source) == original_hash
    cleanup.select([shot])
    spec = tmp_path / "_editor" / "demo.json"
    data = {"music": "none", "end": False, "shots": [{"video": "../door.mp4"}]}
    spec.write_text(json.dumps(data))
    try:
        editor.reel_spec(spec)
        raise AssertionError("raw footage bypassed the selected removal")
    except SystemExit as error:
        assert "cleanup" in str(error)
    data["shots"][0]["video"] = str(clean.relative_to(spec.parent))
    spec.write_text(json.dumps(data))
    editor.main(["reel", str(spec)])
    assert abs(frequency(spec.with_suffix(".mp4")) - 440) < 3
    if shutil.which("om"):
        editor.main(["motion", str(spec)])
        film = next((spec.parent / "demo-motion" / "out").glob("*.mp4"))
        assert abs(frequency(film) - 440) < 3
        assert abs(float(probe(film)["format"]["duration"]) - 1.8) < 0.06


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            with tempfile.TemporaryDirectory() as d:
                fn(Path(d)) if fn.__code__.co_argcount else fn()
            print("ok", name)
