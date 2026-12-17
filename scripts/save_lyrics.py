#!/usr/bin/env python3
"""save_lyrics.py - save the owner's words verbatim before any edit.

Usage:
    python3 save_lyrics.py <song-dir> --from input.txt
    python3 save_lyrics.py <song-dir> --lyrics-file lyrics.txt
    python3 save_lyrics.py <song-dir> --text "..."
    python3 save_lyrics.py <song-dir> --from input.txt --lyrics-file words.txt

The owner's lyric bytes, including section tags and performance cues, are
written to lyrics.txt.  source.json carries the sha256 and byte count.
lyrics_working.txt is a byte-identical copy for the composer to edit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

SEP_RE = re.compile(r"^\s*---\s*$")


def split_paste(text: str) -> tuple[str, str] | None:
    """Return (style, lyrics) at the single --- separator, or None."""
    lines = text.splitlines(keepends=True)
    hits = [i for i, line in enumerate(lines) if SEP_RE.match(line)]
    if len(hits) != 1:
        return None
    i = hits[0]
    return "".join(lines[:i]), "".join(lines[i + 1:])


def write_verbatim(song_dir: str, lyric_text: str, source_label: str) -> dict:
    os.makedirs(song_dir, exist_ok=True)
    path = os.path.join(song_dir, "lyrics.txt")
    raw = lyric_text.encode("utf-8")
    with open(path, "wb") as f:
        f.write(raw)
    with open(os.path.join(song_dir, "lyrics_working.txt"), "wb") as f:
        f.write(raw)
    meta = {
        "schema": "lyrics_source/1",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
        "source": source_label,
    }
    with open(os.path.join(song_dir, "source.json"), "w",
              encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return meta


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="save_lyrics.py")
    ap.add_argument("song_dir")
    ap.add_argument("--from", dest="from_file", default=None,
                    help="owner's paste, with style before a --- line")
    ap.add_argument("--lyrics-file", default=None,
                    help="file containing lyric text only")
    ap.add_argument("--text", default=None,
                    help="lyric text supplied directly")
    args = ap.parse_args(argv)
    given = [bool(args.from_file), bool(args.lyrics_file), args.text is not None]
    if sum(given) != 1 and not (args.from_file and args.lyrics_file):
        print("[lyrics] give one of --from, --lyrics-file or --text "
              "(or --from plus --lyrics-file)", file=sys.stderr)
        return 2
    if args.lyrics_file:
        try:
            with open(args.lyrics_file, encoding="utf-8") as f:
                text = f.read()
        except OSError as exc:
            print(f"[lyrics] cannot read --lyrics-file: {exc}", file=sys.stderr)
            return 2
        label = args.lyrics_file
        style = None
    elif args.text is not None:
        text = args.text
        label = "--text"
        style = None
    else:
        try:
            with open(args.from_file, encoding="utf-8") as f:
                paste = f.read()
        except OSError as exc:
            print(f"[lyrics] cannot read --from: {exc}", file=sys.stderr)
            return 2
        split = split_paste(paste)
        if split is None:
            print("[lyrics] cannot find one clear --- separator between style "
                  "and lyrics; pass --lyrics-file PATH or --text TEXT. No "
                  "lyrics.txt was written.", file=sys.stderr)
            return 2
        style, text = split
        label = args.from_file
    if not text.strip():
        print("[lyrics] the lyric text is empty; no lyrics.txt was written",
              file=sys.stderr)
        return 2
    os.makedirs(args.song_dir, exist_ok=True)
    if style is not None and style.strip():
        with open(os.path.join(args.song_dir, "style.txt"), "w",
                  encoding="utf-8") as f:
            f.write(style)
    meta = write_verbatim(args.song_dir, text, label)
    print(f"[lyrics] saved {meta['bytes']} bytes sha256 {meta['sha256'][:12]} "
          f"to {os.path.join(args.song_dir, 'lyrics.txt')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
