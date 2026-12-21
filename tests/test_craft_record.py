#!/usr/bin/env python3
"""Craft cards stay advisory: show/list only, no init or decision record."""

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


def test_init_is_gone_and_no_record_is_required():
    with tempfile.TemporaryDirectory() as tmp:
        song = os.path.join(tmp, "song")
        os.makedirs(song)
        p = run([CARDS_TOOL, "init", "--song-dir", song])
        assert p.returncode != 0
        assert not os.path.exists(os.path.join(song, "16_work",
                                               "craft_decisions.json"))


def test_package_ignores_missing_or_malformed_record():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_delivery_song(tmp)
        out = os.path.join(tmp, "out.zip")
        p = run_pkg(song, out)
        assert p.returncode == 0, p.stderr
        work = os.path.join(song, "16_work")
        os.makedirs(work, exist_ok=True)
        with open(os.path.join(work, "craft_decisions.json"), "w",
                  encoding="utf-8") as f:
            f.write('{"answers": [], "deviations": [],}')
        p = run_pkg(song, out)
        assert p.returncode == 0, p.stderr


def test_sketch_melody_does_not_print_cards():
    with tempfile.TemporaryDirectory() as tmp:
        song = make_delivery_song(tmp)
        p = run([os.path.join(SCRIPTS, "sketch_melody.py"),
                 "--song-dir", song])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "CRAFT CARD" not in p.stdout
