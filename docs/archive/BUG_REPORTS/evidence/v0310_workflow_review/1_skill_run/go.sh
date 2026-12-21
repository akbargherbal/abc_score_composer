S=/mnt/skills/plugins/abc-score-writer
python3 $S/scripts/compile_abc.py --skeleton blueprint_skeleton.json --fill fill.json -o song.abc --intake intake.json --report song.report.json --validation-out song.validation.abc --strict && python3 $S/scripts/validate_and_inspect.py song.abc --report song.report.json --validation song.validation.abc --craft-out craft.json --plan plan.json --strict
