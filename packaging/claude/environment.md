## Environment (claude.ai)

- Find the skill folder before the first command. It is the folder that
  contains `scripts/paper.py`. Set `SKILL` to that folder and keep it for the
  run. Do not guess a mount path.
- The skill folder is read-only; never write into it.
- Work in `$HOME/song/<slug>/`. Run tools as
  `python3 $SKILL/scripts/<tool>.py ...`.
- `abc2midi` is optional. If it is missing, the notation still builds and the
  validation card says `NOTATION not checked (abc2midi missing)`. Do not
  install packages.
- Deliver by copying `out.zip` to `/mnt/user-data/outputs/`, then call
  `present_files` — or `SendUserFile` if that is the tool your session has.
  Files left in `$HOME` are invisible to the person.
- `out.zip` is the delivery. The score is inside it as `09_song.abc`; do not
  deliver a loose `song.abc` unless the person asks.
- You do the brief, the score and the package in this one conversation, in the
  order below.
