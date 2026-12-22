#!/usr/bin/env python3
"""0.3.16 W5: craft cards are complete, reachable and non-gating."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
ASSETS = os.path.join(BASE, "assets")
CARDS = os.path.join(ASSETS, "craft_cards.json")
TOOL = os.path.join(SCRIPTS, "craft_cards.py")


def run(args):
    return subprocess.run([sys.executable, *args], cwd=BASE,
                          capture_output=True, text=True)


def test_every_card_has_the_required_behavior_and_caveat_fields():
    data = json.load(open(CARDS, encoding="utf-8"))
    assert data["schema"] == "craft_cards/1"
    cards = {c["id"]: c for c in data["cards"]}
    assert set(cards) == {
        "breath_and_answer", "second_voice_character", "bar_rhythm",
        "changed_return", "short_syllabic_values", "pitch_motion",
        "small_chorus_lift", "meter_tempo_choice"}
    for cid, card in cards.items():
        assert card["name"] and card["when"]
        assert 2 <= len(card["witness"]) <= 4, cid
        assert all("vocal" in row and "ins" in row for row in card["witness"])
        assert card["notice"] and card["not_copy"] and card["question"]
        low = card["not_copy"].lower()
        assert "transcription" in low or "template" in low, cid
        assert "?" in card["question"]
    # dataset and reference 2/4 witnesses keep their source ids
    assert "5a30fe55" in cards["breath_and_answer"]["source"]
    assert "541050d9" in cards["second_voice_character"]["source"]
    assert "c35b1038" in cards["meter_tempo_choice"]["source"]
    assert "ajam_f9cb7bf5" in cards["pitch_motion"]["source"]
    # no numeric target chain from dataset aggregates in question fields
    for card in cards.values():
        assert "%" not in card["question"] and ">=" not in card["question"]


def test_tool_prints_named_card_and_rejects_unknown():
    p = run([TOOL, "show", "breath_and_answer"])
    assert p.returncode == 0, p.stderr
    assert "CRAFT CARD breath_and_answer" in p.stdout
    assert "Question:" in p.stdout
    assert "SheetSage2" in p.stdout
    p = run([TOOL, "show", "nope"])
    assert p.returncode == 2
    assert "unknown card" in p.stderr
    p = run([TOOL, "list"])
    assert p.returncode == 0
    assert "second_voice_character" in p.stdout


def test_docs_no_longer_ask_for_a_craft_record():
    files = [os.path.join(BASE, "SKILL.md"),
             os.path.join(BASE, "README.md")]
    for folder in ("references", "agents"):
        files += [os.path.join(BASE, folder, f)
                  for f in sorted(os.listdir(os.path.join(BASE, folder)))
                  if f.endswith(".md")]
    for path in files:
        text = open(path, encoding="utf-8").read()
        assert "craft_cards.py init" not in text, path


def test_craft_cards_init_is_not_a_command():
    with tempfile.TemporaryDirectory() as tmp:
        p = run([TOOL, "init", "--song-dir", tmp])
        assert p.returncode != 0
        assert not os.path.exists(os.path.join(tmp, "16_work",
                                               "craft_decisions.json"))


def test_sketch_prints_melody_data_without_cards_or_melody():
    import tempfile
    sys.path.insert(0, os.path.join(BASE, "tests"))
    from test_arrangement import make_song, suggest_and_apply, ANTARA
    with tempfile.TemporaryDirectory() as tmp:
        song = make_song(tmp, ANTARA)
        suggest_and_apply(song)
        p = run([os.path.join(SCRIPTS, "sketch_melody.py"), "--song-dir", song])
        assert p.returncode == 0, p.stdout + p.stderr
        assert "CRAFT CARD" not in p.stdout
        assert "weights:" in p.stdout
        assert not os.path.exists(os.path.join(song, "melody.json"))
        assert "a one-bar cell repeats across" not in p.stdout
        with open(os.path.join(BASE, "SKILL.md"), encoding="utf-8") as f:
            skill = f.read()
        assert "craft_cards.py show meter_tempo_choice small_chorus_lift breath_and_answer" in skill


def test_second_voice_card_does_not_show_abc_cells():
    p = run([TOOL, "show", "second_voice_character"])
    assert p.returncode == 0, p.stderr
    assert "degree:beats" in p.stdout
    assert "c2cde2cdedc2D2E2" not in p.stdout
