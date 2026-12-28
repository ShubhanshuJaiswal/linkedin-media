#!/bin/bash
# Blog image without a video (owner, 2026-12-28: no LinkedIn video any more). Needs /home/claude/work/script.py with SCENES
# (3D diagram scenes for BLOG before_scene / after_scene; spoken "lines" only set timing) and BLOG. Output: final/blog_image.jpg
set -e
cd /home/claude/work
rm -f timing.json
python3 -I build_data.py --est
T=$(python3 -c "
import json; D=json.load(open('web/data.json')); import sys; sys.path.insert(0,'/home/claude/work'); import script
e={s['id']:s['end'] for s in D['scenes']}
print(round(e[script.BLOG['before_scene']]-0.7,2), round(e[script.BLOG['after_scene']]-0.7,2))")
set -- $T
python3 -I stills_clean.py $1:/home/claude/work/f_old.png $2:/home/claude/work/f_new.png
mkdir -p final && python3 -I blog_image.py
echo IMAGEDONE
