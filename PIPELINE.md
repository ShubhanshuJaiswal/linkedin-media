# Daily LinkedIn pipeline (Shubhanshu Sharad Jaiswal)

Every evening a scheduled run makes the NEXT day's three LinkedIn posts and queues them in Buffer.
Owner: CCIE Data Center, NSX, Cisco SD-WAN architect. Posts go to his personal profile, fully automatic.

## What gets posted (Europe/Amsterdam)
| Time  | Post | Media |
|-------|------|-------|
| 08:00 | Blog post: 1,800-2,500 chars of text, ends with a question, short "Sources:" line, 3-5 hashtags | `blog.jpg` 1080x1350 before/after image |
| 12:30 | Short: 3 short lines + "full breakdown on my profile at 17:30" | `short.mp4` 1080x1920, 45-58 s |
| 17:30 | Video post: one-line hook, chapter timestamps (from timing.json), Sources line, hashtags | `video.mp4` 1280x720, 4:30-5:30 |

Buffer: organization `6b1674c1fb2f1e9eb3bb1798`, LinkedIn channel `6b16b2cd5ead0a865d44b79f`.
Free plan: no LinkedIn first comment (put sources in the body), max 10 queued posts.
Media URLs: `https://raw.githubusercontent.com/ShubhanshuJaiswal/linkedin-media/main/<YYYY-MM-DD>/<file>` (date = posting day).
Force-push and GitHub releases are refused in these sessions: commit normally; `git rm` media folders older than 4 days.

## Topics
Cisco SD-WAN, Cisco ACI / data center, VMware NSX / VCF, Azure/AWS cloud networking, routing, switching, anything data center.
Check `topics.md` and never repeat a topic or angle from the last 60 days. Prefer a current angle (vendor release, advisory,
RFC, design shift from the last ~4 weeks) explained with durable fundamentals. Rotate domains day to day.

## Accuracy rules (posts go out under his name, unreviewed)
- Every fact comes from a source you fetched today: vendor docs, release notes, vendor blogs, RFCs, PSIRT advisories, reputable press.
- No invented CLI output, version numbers, scale numbers or performance figures. If a number isn't in a source, leave it out.
- No first-person anecdotes or claims about his projects or customers. No customer names. No employer (NTT DATA) mentions.
- Hedge where sources hedge ("announced", "documented for"), and tell readers to check the vendor support matrix.
- No vendor bashing, no hype words ("game-changer", "revolutionary").

## Build (cloud workspace)
```bash
mkdir -p /home/claude/work /home/claude/tts && cp -r /home/claude/linkedin-media/pipeline/* /home/claude/work/
cd /home/claude/work && mkdir -p cache stills final && (cd web && npm i >/dev/null 2>&1)
pip install --break-system-packages -q kokoro-onnx soundfile soxr playwright pillow
cd /home/claude/tts && curl -sL -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx \
  && curl -sL -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
1. Write `/home/claude/work/script.py` (SCENES, BLOG, optional THUMB) and `script_short.py`, using `examples/` as the format reference.
   - Long: 680-760 spoken words, 10-12 scenes, hook in the first 3 sentences, ends with a question for comments.
   - Short: 110-135 words, 4-5 scenes, last scene visual `ctanet` {label, sub:"5-MIN VIDEO ON MY PROFILE"}.
   - `script_short.py` must start with `import sys; sys.path.insert(0, "/home/claude/work")` before importing from script.
   - Write lines for the ear: spell numbers and acronyms the way they should be spoken ("M P B G P", "nine point one").
     Captions are cleaned by the CAPFIX list in web/render.js; add entries there for new spoken forms (e.g. "B G P" -> "BGP").
2. Visual builders (web/render.js): `net` (topology with nodes/links/flows/hl/bgp), `encap` (two overlays or a header stack),
   `routes` (route cards between two routers), `ctanet`, plus `checklist`, `loop`, `stats`, `timeline`, `linechart`, `globe`.
   Add or extend a builder when a topic needs it (e.g. SD-WAN overlay with controllers, ACI EPG/contract view, cloud hub/spoke).
   Keep everything deterministic (no Math.random / Date).
3. `python3 -I tts_all.py && SHORT=1 python3 -I tts_all.py` (voice am_michael), then `python3 -I build_data.py`.
4. Check visuals before the full render: `SD=stills python3 -I capture.py --stills t1,t2,...` (one per scene), tile and LOOK.
   Fix labels clipped at edges, overlaps with captions (bottom ~130 px) or bullets (top-right), empty frames.
5. `bash render_all.sh` (≈10 min; run in background and poll). Outputs final/video.mp4, final/short.mp4, final/blog_image.jpg.
6. Contact-sheet both videos and look at them; check durations with ffprobe.

## Publish
1. Copy to `/home/claude/linkedin-media/<posting-date>/` as video.mp4, short.mp4, blog.jpg; `git rm -r` dated folders older than 4 days;
   append the topic to `topics.md`; commit and `git push origin HEAD:main`.
2. Buffer `create_post` x3 with `mode: customScheduled`, `schedulingType: automatic`, dueAt = posting date 08:00 / 12:30 / 17:30
   with the Amsterdam offset (+01:00 winter, +02:00 summer). Image alt text required.
3. Check each result has status "scheduled" and the asset shows a duration / dimensions. If Buffer rejects a media URL, retry once
   after 60 s (raw.githubusercontent can lag right after a push).
