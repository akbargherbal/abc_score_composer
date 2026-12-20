"""0.3.17 W2: cards before writing; record JSON syntax checked, never gated."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
CARDS_TOOL = os.path.join(SCRIPTS, "craft_cards.py")
CARDS = os.path.join(BASE, "assets", "craft_cards.json")
sys.path.insert(0, os.path.join(BASE, "tests"))
from test_package_out import make_delivery_song, run as run_pkg  # noqa: E402


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def test_every_card_label_has_one_before_and_no_duplicate():
    data = json.load(open(CARDS, encoding="utf-8"))
    for card in data["cards"]:
        p = run([CARDS_TOOL, "show", card["id"]])
        assert p.returncode == 0, p.stderr
        label = p.stdout.splitlines()[0]
        assert "before before" not in label
        assert label.count("before") == 1, label
    p = run([CARDS_TOOL, "list"])
    assert "before before" not in p.stdout


def test_init_writes_all_eight_empty_cards_and_never_overwrites():
    with tempfile.TemporaryDirectory() as tmp:
        song = os.path.join(tmp, "song")
        os.makedirs(song)
        p = run([CARDS_TOOL, "init", "--song-dir", song])
        assert p.returncode == 0, p.stderr
        path = os.path.join(song, "16_work", "craft_decisions.json")
        assert p.stdout.strip() == path
        data = json.load(open(path, encoding="utf-8"))
        expected = {c["id"] for c in json.load(
            open(CARDS, encoding="utf-8"))["cards"]}
        assert {a["card"] for a in data["answers"]} == expected
        assert all(a["answer"] == "" and "question" in a for a in
                   data["answers"])
        assert data["deviations"] == []
        data["answers"][0]["answer"] = "kept"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        p = run([CARDS_TOOL, "init", "--song-dir", song])
        assert p.returncode == 0
        again = json.load(open(path, encoding="utf-8"))
        assert again["answers"][0]["answer"] == "kept"


def test_package_accepts_missing_or_partial_record():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_delivery_song(tmp)
        out = os.path.join(tmp, "out.zip")
        p = run_pkg(song, out)
        assert p.returncode == 0, p.stderr
        work = os.path.join(song, "16_work")
        os.makedirs(work, exist_ok=True)
        with open(os.path.join(work, "craft_decisions.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"answers": [{"card": "bar_rhythm"}],
                       "deviations": [{"card": "phrasing", "reason": "x"}]}, f)
        p = run_pkg(song, out)
        assert p.returncode == 0, p.stderr


def test_package_refuses_malformed_or_wrong_shape_record():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_delivery_song(tmp)
        out = os.path.join(tmp, "out.zip")
        work = os.path.join(song, "16_work")
        os.makedirs(work, exist_ok=True)
        path = os.path.join(work, "craft_decisions.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write('{"answers": [], "deviations": [],}')
        p = run_pkg(song, out)
        assert p.returncode != 0
        assert "16_work/craft_decisions.json" in p.stderr
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"answers": {}}, f)
        p = run_pkg(song, out)
        assert p.returncode != 0
        assert "list 'answers'" in p.stderr
