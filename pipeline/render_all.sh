set -e
cd /home/claude/work
python3 -I build_data.py
python3 -I capture.py /home/claude/work/video_silent.mp4 > cap_long.log 2>&1
python3 -I mix_audio.py && ffmpeg -v error -y -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 soundtrack.wav
ffmpeg -v error -y -i video_silent.mp4 -i soundtrack.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart final/video.mp4
T=$(python3 -c "
import json,sys; sys.path.insert(0,'/home/claude/work'); import script
D=json.load(open('timing.json')); e={s['id']:s['end'] for s in D['scenes']}
print(round(e[script.BLOG['before_scene']]-0.7,2), round(e[script.BLOG['after_scene']]-0.7,2))")
set -- $T
python3 -I stills_clean.py $1:/home/claude/work/f_old.png $2:/home/claude/work/f_new.png
python3 -I blog_image.py
# The daily Short was dropped on 2026-12-07. MAKE_SHORT=1 still renders one if a script_short.py exists.
if [ "${MAKE_SHORT:-0}" = "1" ]; then
SHORT=1 python3 -I build_data.py && python3 -I capture.py /home/claude/work/short_silent.mp4 > cap_short.log 2>&1
SHORT=1 python3 -I mix_audio.py && ffmpeg -v error -y -i mix_raw_short.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 soundtrack_short.wav
ffmpeg -v error -y -i short_silent.mp4 -i soundtrack_short.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart final/short.mp4
fi
echo ALLDONE
