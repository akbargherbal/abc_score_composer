#!/usr/bin/env python3
"""0.3.11 W2: save the owner's words verbatim and check against them."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(BASE, "scripts")
SAVE = os.path.join(SCRIPTS, "save_lyrics.py")
CHECK = os.path.join(SCRIPTS, "check_lyrics.py")


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True)


def test_from_saves_tags_and_cues_byte_for_byte(tmp_path):
    paste = ("Style: dark\n---\n"
             "[Verse 1 | dark brooding vocals]\n"
             "وَلَقَدْ ذَكَرْتُكِ وَالرِّمَاحُ نَوَاهِلٌ\n")
    inp = tmp_path / "input.txt"
    inp.write_text(paste, encoding="utf-8")
    song = tmp_path / "song"
    p = run(SAVE, str(song), "--from", str(inp))
    assert p.returncode == 0, p.stderr
    want = paste.split("---\n", 1)[1].encode("utf-8")
    assert (song / "lyrics.txt").read_bytes() == want
    assert (song / "lyrics_working.txt").read_bytes() == want
    meta = json.loads((song / "source.json").read_text(encoding="utf-8"))
    assert meta["schema"] == "lyrics_source/1"
    assert meta["sha256"] == hashlib.sha256(want).hexdigest()
    assert meta["bytes"] == len(want)


def test_no_separator_stops_and_writes_nothing(tmp_path):
    inp = tmp_path / "input.txt"
    inp.write_text("just some words\n", encoding="utf-8")
    song = tmp_path / "song"
    p = run(SAVE, str(song), "--from", str(inp))
    assert p.returncode == 2
    assert "lyrics-file" in p.stderr
    assert not (song / "lyrics.txt").exists()


def test_retyped_source_fails_hash_check(tmp_path):
    paste = "style\n---\n[Verse 1 | voice]\nيا ليل\n"
    inp = tmp_path / "input.txt"
    inp.write_text(paste, encoding="utf-8")
    song = tmp_path / "song"
    assert run(SAVE, str(song), "--from", str(inp)).returncode == 0
    (song / "lyrics.txt").write_text("[Verse 1]\nيا ليل\n", encoding="utf-8")
    p = run(CHECK, str(song))
    assert p.returncode == 1
    assert "[source_changed]" in p.stderr


def test_missing_source_record_names_the_saver(tmp_path):
    song = tmp_path / "song"
    song.mkdir()
    (song / "lyrics.txt").write_text("يا ليل\n", encoding="utf-8")
    (song / "lyrics_working.txt").write_text("يا ليل\n", encoding="utf-8")
    p = run(CHECK, str(song))
    assert p.returncode == 1
    assert "save_lyrics.py" in p.stderr


def test_raw_paste_without_separator_splits_at_section_header(tmp_path):
    style = "Maqam Kurd, 4/4, melismatic"
    lyrics = "[Verse 1 | soft]\nيا ليل يا عين\nقلبي تعب\n"
    paste = style + "\n" + lyrics
    inp = tmp_path / "input.txt"
    inp.write_bytes(paste.encode("utf-8"))
    before = hashlib.sha256(inp.read_bytes()).hexdigest()
    song = tmp_path / "song"
    p = run(SAVE, str(song), "--from", str(inp))
    assert p.returncode == 0, p.stderr
    assert (song / "lyrics.txt").read_bytes() == lyrics.encode("utf-8")
    meta = json.loads((song / "source.json").read_text(encoding="utf-8"))
    assert meta["sha256"] == hashlib.sha256(lyrics.encode("utf-8")).hexdigest()
    assert (song / "style.txt").read_text(encoding="utf-8") == style + "\n"
    assert hashlib.sha256(inp.read_bytes()).hexdigest() == before


def test_raw_paste_with_lyrics_heading_and_ambiguous_paste(tmp_path):
    lyrics = "[Verse 1]\nيا ليل\n"
    paste = "Maqam Kurd, 4/4\n[Lyrics]\n" + lyrics
    inp = tmp_path / "input.txt"
    inp.write_text(paste, encoding="utf-8")
    song = tmp_path / "song"
    p = run(SAVE, str(song), "--from", str(inp))
    assert p.returncode == 0, p.stderr
    assert (song / "lyrics.txt").read_text(encoding="utf-8") == lyrics
    assert (song / "style.txt").read_text(encoding="utf-8") == "Maqam Kurd, 4/4\n"
    bad = tmp_path / "ambiguous.txt"
    bad.write_text("style line\nnot a header\njust words\n", encoding="utf-8")
    song2 = tmp_path / "song2"
    p = run(SAVE, str(song2), "--from", str(bad))
    assert p.returncode == 2
    assert not (song2 / "lyrics.txt").exists()
    assert not (song2 / "style.txt").exists()


def test_plain_lyrics_heading_before_separator_is_stripped_from_style(tmp_path):
    paste = "Maqam Ajam, 2/4, oud\nLyrics:\n---\n[Verse 1]\nيا ليل\n"
    inp = tmp_path / "input.txt"
    inp.write_bytes(paste.encode("utf-8"))
    song = tmp_path / "song"
    p = run(SAVE, str(song), "--from", str(inp))
    assert p.returncode == 0, p.stderr
    assert (song / "style.txt").read_text(encoding="utf-8") == "Maqam Ajam, 2/4, oud\n"
    assert (song / "lyrics.txt").read_text(encoding="utf-8") == "[Verse 1]\nيا ليل\n"
    assert hashlib.sha256(inp.read_bytes()).hexdigest() == hashlib.sha256(paste.encode("utf-8")).hexdigest()
