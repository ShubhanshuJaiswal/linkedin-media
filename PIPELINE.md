# Daily LinkedIn pipeline (Shubhanshu Sharad Jaiswal)

Every evening a scheduled run makes the NEXT day's two LinkedIn posts and queues them in Buffer.
**Owner's rules (2026-12-28): Network Enthusiast blog DAILY, LinkedIn on ALTERNATE days, NO video.** Every evening run makes the next day's
blog article (Blogger cross-post below) and its image. Only when neither the posting date nor the day before has LinkedIn posts in Buffer does it
also queue ONE LinkedIn post at 08:00 (blog text + image). No LinkedIn video: skip HOOK, voice (tts_all.py), render_all.sh, the video post text,
the 17:30 post and "The first 5 seconds"; make the image with `bash /home/claude/work/image_only.sh` (estimated timing, no voice). The video
sections below are kept only as reference. topics.md rows end with "LinkedIn: yes" or "LinkedIn: no".
Owner: CCIE Data Center, NSX, Cisco SD-WAN architect. Posts go to his personal profile, fully automatic.

## What gets posted (Europe/Amsterdam)
**Posting date (late runs, owner's rule since 2026-12-12):** the run normally starts in the evening and posts the NEXT day. If a run starts
after midnight Amsterdam time (a late or delayed evening run) and TODAY has no posts queued in Buffer, the posting date is TODAY:
blog at 08:00, or at the next :00/:30 slot at least 20 minutes after you schedule it if 08:00 is already close or past; video at 17:30.
If today already has posts, use tomorrow as usual.

| Time  | Post | Media |
|-------|------|-------|
| 08:00 | Blog post (alternate days): 1,800-2,500 chars of text, ends with a question, short "Sources:" line, 3-5 hashtags | `blog.jpg` 1080x1350 before/after image |
| (none) | No LinkedIn video since 2026-12-28 | - |

Buffer: organization `6b1674c1fb2f1e9eb3bb1798`, LinkedIn channel `6b16b2cd5ead0a865d44b79f`.
Free plan: no LinkedIn first comment (put sources in the body), max 10 queued posts.
Media URLs: `https://raw.githubusercontent.com/ShubhanshuJaiswal/linkedin-media/main/<YYYY-MM-DD>/<slug>-video.mp4` and
`.../<YYYY-MM-DD>/<slug>-blog.jpg` (date = posting day, slug = short topic name, e.g. `aws-sse-connect`).
NEVER reuse a file path or overwrite an existing media file: Buffer caches media by URL, so a reused path publishes the OLD file
(this happened on 2026-12-08: the blog went out with the previous day's diagram). If a path already exists, add `-2`.
Force-push and GitHub releases are refused in these sessions: commit normally; `git rm` media folders older than 4 days.

No daily Short (dropped 2026-12-07 at the owner's request). Don't make `script_short.py` or `short.mp4`, and don't
mention a Short or a 12:30 post in either post's text.

## Topics
Domains to rotate through:
- Cisco SD-WAN; Cisco ACI / Nexus data center; VMware NSX / VCF; routing; switching; anything data center.
- Cloud network design scenarios: AWS (e.g. Transit Gateway / Cloud WAN, VPC Lattice, PrivateLink, Direct Connect, inspection VPCs),
  Azure (hub-and-spoke vs Virtual WAN, Route Server, Private Link / Private DNS, ExpressRoute, Azure Firewall placement),
  GCP (Shared VPC, Network Connectivity Center, Private Service Connect, Cloud Interconnect, Cloud NGFW / hierarchical policies).
- Zero Trust (vendor-neutral and multi-vendor): NIST SP 800-207 architecture (PE/PA/PEP), CISA Zero Trust Maturity Model,
  ZTNA vs VPN, identity- and device-posture-based access, microsegmentation (e.g. NSX DFW, ACI contracts / ESGs, cloud
  security groups), SASE / SSE, continuous verification. Ground it in NIST / CISA documents or vendor reference designs.
- Cisco DevNet / network automation: Cisco platform APIs (SD-WAN Manager, Catalyst Center, ACI / APIC, Nexus Dashboard,
  Meraki), NETCONF / RESTCONF / YANG and gNMI, model-driven telemetry, Ansible and Terraform providers for Cisco, pyATS / Genie
  testing, Python, NetDevOps / CI-CD for network changes, DevNet sandboxes and learning paths. Any code or API call shown must match
  the vendor's published docs or examples exactly (endpoint paths, module names, YANG paths); keep snippets short; never invent
  output.
- Zscaler / SSE design scenarios: ZIA, ZPA, Branch Connector (branch deployment, traffic forwarding to ZIA/ZPA,
  HA, coexistence with SD-WAN edges), Zero Trust Branch, Cloud Connector, GRE/IPsec tunnel design, app-connector placement,
  coexistence with SD-WAN.
A "design scenario" post walks one concrete requirement (e.g. "inspect all spoke-to-spoke traffic in Azure") through the documented
reference design: the components, the traffic path, and the trade-offs / limits the vendor doc lists. Base it on the vendor's own
architecture centre or design guide (AWS Prescriptive Guidance / Architecture Center / whitepapers, Azure Architecture Center /
Cloud Adoption Framework, Google Cloud Architecture Center, Zscaler help / reference architectures), plus any change from the last
~4 weeks if there is one.
Check `topics.md` and never repeat a topic or angle from the last 60 days. Prefer a current angle (vendor release, advisory,
RFC, design shift from the last ~4 weeks) explained with durable fundamentals. Rotate domains day to day; across any 7 days,
include at least two cloud (AWS / Azure / GCP) or Zscaler scenarios and at least one Zero Trust post, and don't use the same cloud vendor two days running.

## Diagrams from design documents
Vendor diagrams are copyrighted and the workspace cannot download them (the shell can't reach vendor sites; WebFetch returns text).
Never copy, trace or screenshot a vendor diagram, and never use vendor logos or official service icons. Instead, read the design
doc and REDRAW the topology as an original diagram with the render.js builders (generic labelled boxes such as "Transit Gateway",
"Inspection VPC", "ZPA App Connector"): same components and traffic flow, our own layout and style. Put a small credit on the
frame / blog image ("Based on: <doc title>, <vendor>") and name the doc in the post's Sources line.
Build a builder when a scenario needs it and commit it to pipeline/web/render.js so later runs can reuse it, e.g. `cloudhub`
(regions / VPCs / VNets around a hub, with attachments and a highlighted path) and `sse` (users and branches -> SSE cloud -> apps,
with tunnels and connectors).

## The first 5 seconds (most important part of the video)
LinkedIn autoplays videos muted in the feed and people decide in about 2-3 seconds whether to stay. Every video must:
- Set `HOOK = {"tag": "...", "line1": "...", "line2": "...", "dur": 5}` in script.py. render.js shows it as a big headline over the
  first 5 s (tag = short coral label such as "VCF 9.1" / "CVE" / "AZURE"; line1 white, line2 gold; max ~22 characters per line,
  ALL CAPS). It must make sense with the sound off and name a concrete stake for a network engineer: a bottleneck, an outage risk,
  a cost, a limit, a change they must act on, or a common mistake. Never a topic label ("EVPN EXPLAINED") or a question with an obvious answer.
- First spoken sentence: max 12 words, starts at 0.15 s, says the same stake in other words (no greeting, no "in this video",
  no name, no "today we'll look at", no slow scene-setting). Second sentence opens a loop the video pays off later.
- First scene: the most dynamic visual of the video, moving from frame one: flows / highlights with "at": 0 (packets already
  travelling, the problem node already glowing), not a static diagram that comes alive after 5 s.
- Check frames at 0.0, 1.0, 2.5 and 4.5 s before the full render: headline readable, diagram visible under it, something moving,
  nothing covered by the caption box.
- Video post text: the first line (before LinkedIn's "...see more") restates the hook in plain words. In Buffer set the video
  `metadata.thumbnailOffset` to 2500 so the cover frame shows the hook headline.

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
1. Write `/home/claude/work/script.py` (SCENES, BLOG, HOOK, optional THUMB), using `examples/` as the format reference.
   For redrawn design-doc diagrams set `CREDIT = "Based on: <doc>, <vendor>"` and `CREDIT_SCENES = [scene ids]` (small line
   bottom-left of those frames) and `BLOG["credit"]` (bottom of the blog image).
   - Long: 680-760 spoken words, 10-12 scenes, hook in the first 3 sentences, ends with a question for comments.
   - Write lines for the ear: spell numbers and acronyms the way they should be spoken ("M P B G P", "nine point one").
     Captions are cleaned by the CAPFIX list in web/render.js; add entries there for new spoken forms (e.g. "B G P" -> "BGP").
2. Visual builders (web/render.js): `net` (topology with nodes/links/flows/hl/bgp), `encap` (two overlays or a header stack),
   `routes` (route cards; `hud` sets the caption), `sse` (zones + users/branches/SSE/TGW/VPC nodes with flows; see
   examples/script_sse.py), `ctanet`, `sdwan` (control components / WAN edges / DC hub; `down` marks nodes OFFLINE, flow waypoints may be [x,y];
   see examples/script_sdwan.py), `cli` (terminal panel typing verbatim vendor config lines per sentence), plus `checklist`, `loop`, `stats`,
   `timeline`, `linechart`, `globe`. Checklist items: max ~20 characters or they clip.
   `api` (DevNet API-call panel: request lines like cli plus `status:[[text, sentence, color]]` pills under the panel; see examples/script_devnet.py),
  `netdevops` (change pipeline: kinds repo, runner, virt, hw, prod plus all sse kinds). Note: cli/api panels are HUD-only, so blog
  before/after scenes must be 3D diagram scenes (stills_clean hides the HUD).
  `zt` (Zero Trust access: user + client, IdP, broker / policy decision capsule, app connectors / PEPs, private apps; kinds
   client, idp, pep plus all sse kinds; see examples/script_zt.py).
   `aci` (Cisco ACI policy view: VRF zone, EPGs, VMs, L3Out external EPG; ESGs as zones that fade in with zone `"at": sentence`;
   kinds epg, vm, extepg, apic plus all sse kinds; zone `lx`/`ly` move its label, `fill` sets opacity; see examples/script_aci.py).
   `mcloud` (cloud-to-cloud private interconnect: VPCs, VGW / TGW / Cloud WAN CNE hubs, DX gateway attach point, managed interconnect,
   other cloud's router; physical view with links in facilities and `down` for maintenance; kinds dxgw, ic, csp, lnk, cne plus all sse kinds;
   see examples/script_mcloud.py).
   `nsxvpc` (VCF 9.1 NSX VPC networking: physical VLAN gateway, Distributed VLAN connection (DLC), Distributed Transit Gateway, VPC Gateway,
   VMs on the legacy VLAN port group vs in the VPC subnet; kinds pgw, dlc, dtgw, vpcgw, dvm, ovm plus all sse kinds; see examples/script_nsxvpc.py). The `loop` visual needs short items (~12 characters) or the side labels clip.
   `rmap` (route-map / route-policy rule panel, HUD-only: routes-in cards -> one rule with MATCH / ACTION / NEXT STEP -> routes-out cards;
   input cards marked 'drop' get a red strike; `at:{inp, rule, out}` sentences; set bullets=[] on these scenes; see examples/script_rmap.py).
   `ztb` (Zero Trust Branch / agentless device segmentation: branch VLAN endpoints, core switch on a trunk to the branch gateway appliance, Zero Trust
   Exchange; kinds dev, csw, ztgw plus all sse kinds; all sse-based builders also take `marks:[{x,y,text,color,at}]` pills such as BLOCKED or /32;
   see examples/script_ztb.py).
   `evpn` (campus BGP EVPN VXLAN fabric: access leaves, anchor group at aggregation, endpoints in one stretched subnet; kinds leaf, anchor, host
   plus all sse kinds; leaf-to-leaf arcs via [x,y] waypoints, marks for RT-2 / RT-5 / slice pills; marks take `s` for a smaller pill; see examples/script_evpn.py).
   `sla` (SD-WAN application-aware routing, HUD-only: `cls:{name, th:[[metric, limit]]}` + `rows:[{name, at, cells:['ok'|'bad'..], verdict, color}]`
   checks paths against one SLA class (OK / OVER only, no invented measurements); `win:[{label, n, unit, total, color, at, speed}]` draws poll windows
   filling up (e.g. 6 x 10 min vs 6 x 10 s), `gap` sets row spacing; set bullets=[] on these scenes; see examples/script_eaar.py).
   `psci` (GCP Private Service Connect interface / managed service egress: producer VPC with multi-NIC producer VM, network attachment
   subnet in the consumer VPC, consumer subnets / on-prem reach, Cloud DNS private zone; kinds pvm, natt, dnsz plus all sse kinds; see examples/script_psci.py).
   `vpcgates` (VCF 9.1 NSX VPC "four gates": VPCs on one transit gateway, VNA, data center; kinds vna, dfwvm plus all sse / nsxvpc kinds;
   `gates:[{x,y,n,at,color,pass,shut}]` numbered gate rings that pop in, turn teal on `pass` or coral + pulse on `shut`; see examples/script_vpcgates.py).
   `ztplan` (NIST SP 800-207 migration / Zero Trust planning: subjects column with human user, privileged admin, service account / NPE,
   inventory feeding the policy engine (sse capsule) and policy admin, PEP, resources; kinds admin, npe, inv plus all sse / zt kinds;
   marks pop UNKNOWN / KNOWN / REPORT ONLY pills; see examples/script_ztplan.py).
   `pbr` (policy-based routing, e.g. AWS Transit Gateway policy tables: sse/cloudhub diagram plus `ptable:{title, note, rows:[{n, match, to, color, at}],
   hit:[[row, sentence]]}` rule panel on the left; with ptable the camera shifts right, so keep node x within -4.4..3.6, no tags, bullets=[]; see examples/script_pbr.py).
   `apiauth` (controller API access, e.g. SD-WAN Manager: callers (script / CI runner / NOC user / secret store) -> controller -> WAN edges;
   kinds script, mgr, vault plus all sse kinds; `pool:{x,y,cols,rows,label,fill:[sentence,secs]|full|one:sentence,evict:sentence,evictLabel}`
   draws a symbolic session table that fills, keeps one reused cell lit, or turns the least recently used cell coral; see examples/script_sdwanapi.py).
   `nsp` (Azure Network Security Perimeter: perimeter zone around PaaS members, profile, log workspace, outside callers (CIDR / service tag /
   Private Link) and outbound destinations (allowed FQDN / any host); kinds paas, prof, logw, ext, stag, plink plus all sse kinds; see examples/script_nsp.py).
   `acipbr` (Cisco ACI policy-based redirect / service graph: spines, consumer / service / provider leaves, client and web EPG endpoints, firewalls
   under the service leaf; kinds spine, sleaf plus all sse / aci / evpn kinds (fw for the service node); flows with [x,y] waypoints for leaf -> firewall -> leaf;
   keep pairs of marks under neighbouring firewalls apart (put the second beside, e.g. x 2.9, y -0.15); see examples/script_acipbr.py).
   `bgprpki` (BGP route origin validation / hijack view: forged-origin announcer, fake server, a transit that drops RPKI invalids and one that
   does not, the ROA object, the real prefix / server, users following the longest match; kinds hij, fakep, rov, nrov, roa, pool, miner plus all
   sse kinds; marks default s .27*1.3 reads well; see examples/script_bgprpki.py).
   Open-loop style (owner's house style since 2026-12-10; skill open-loop-reels): per scene, `q=[[sentence, x, y]]` pops a red "?"
   with a loop arc at HUD pixel x,y (1280x720) where a question opens; `mech=[sentence, "NAME", seconds]` shows the big named-mechanism
   card (waits for the hook headline in scene 0; keep it short so it doesn't hide the "?" pop); `kw=[word per sentence]` highlights
   that word in the caption green, or red with a leading "!" (write it as the caption shows it after CAPFIX, e.g. "VPC" not "V P C");
   `close=[sentence]` plays a chime where a loop closes. mix_audio adds pops on "?" and keywords and a whoosh on the mechanism card.
   Keep bullets to 3 per diagram scene, or they cover the right side of the diagram. Node labels over ~14 characters clip.
   Add or extend a builder when a topic needs it (e.g. SD-WAN overlay with controllers, ACI EPG/contract view, cloud hub/spoke).
   Keep everything deterministic (no Math.random / Date).
3. `python3 -I tts_all.py` (voice am_michael), then `python3 -I build_data.py`.
4. Check visuals before the full render: `SD=stills python3 -I capture.py --stills t1,t2,...` (one per scene), tile and LOOK.
   Fix labels clipped at edges, overlaps with captions (bottom ~130 px) or bullets (top-right), empty frames.
5. `bash render_all.sh` (≈10 min; run in background and poll). Outputs final/video.mp4 and final/blog_image.jpg.
6. Contact-sheet the video and look at it; check durations with ffprobe.

## Publish
1. Copy to `/home/claude/linkedin-media/<posting-date>/` as `<slug>-video.mp4` and `<slug>-blog.jpg` (new, never-used paths; check with `ls` first); `git rm -r` dated folders older than 4 days;
   append the topic to `topics.md`; commit and `git push origin HEAD:main`.
2. Buffer `create_post` x2 with `mode: customScheduled`, `schedulingType: automatic`, dueAt = posting date 08:00 / 17:30
   with the Amsterdam offset (+01:00 winter, +02:00 summer). Image alt text required.
   If `upload_asset` is refused (connector permission error, seen 2026-12-08), pass the raw URL directly in `create_post`:
   `assets: [{image: {url, metadata: {altText}}}]` / `[{video: {url, metadata: {thumbnailOffset: 2500, title}}}]`; Buffer fetches it.
3. Check each result has status "scheduled" and the asset shows a duration / dimensions. If Buffer rejects a media URL, retry once
   after 60 s (raw.githubusercontent can lag right after a push).

## Blogger cross-post (owner, 2026-12-21)
A longer blog version of the same topic goes to https://network-enthusiast.blogspot.com/ at the same 08:00 time (owner, 2026-12-24:
"when you post on blogs, make it like blog"). It is NOT the LinkedIn text; see "Blog article" below. Before the commit in Publish step 1:
1. Save the final LinkedIn text (hashtag line last) to `/home/claude/work/blog.txt`: only its Sources line and hashtags are used on the blog.
   Then write the blog article to `/home/claude/work/article.md` and check it with `python3 pipeline/blog_body.py /home/claude/work/article.md`.
2. Blog SEO (owner, 2026-12-21; see "Blog SEO" below): pick the primary keyword and 2-4 secondary keywords from
   `blog/KEYWORDS.md`, write the title, a 140-160 character search description, a short URL phrase and 3-4 FAQ pairs
   in /home/claude/work/faq.txt ("Q: ..." line, "A: ..." line, blank line between pairs).
   Title: the topic and the stake in plain words, 50-70 characters, no emoji, no hashtags, STARTING WITH THE PRIMARY KEYWORD
   as people search it (e.g. "Private Service Connect Interfaces: Fence Managed Service Egress to One Subnet").
3. From the repo root: `python3 pipeline/blog_post.py --article /home/claude/work/article.md --text /home/claude/work/blog.txt --date <posting-date> --slug <slug>
   --title "<title>" --image final/blog_image.jpg --alt "<the Buffer image alt text>" --keyword "<primary>"
   --keywords "<secondary 1>, <secondary 2>" --description "<140-160 chars>" --url-slug "<primary keyword + 1-3 words>"
   --faq /home/claude/work/faq.txt --source-links /home/claude/work/sources.txt` (use `--time` if the LinkedIn blog slot moved).
   It writes `blog/posts/<date>-<slug>.json` and `blog/images/<date>-<slug>.jpg`. Open the JSON and check the HTML
   (headings, bullets, Sources line, labels from the hashtags).
4. Commit them with the rest. `blog/` is permanent: never `git rm` anything under it in the 4-day cleanup.
5. The push starts the GitHub Action "Publish to Blogger", which schedules the post. You cannot reach Blogger from the
   workspace; after the push, check the run with `gh run list --workflow blogger.yml --limit 1` and, once finished,
   `git pull` and read `blog/published.json` for the post's status (SCHEDULED/LIVE). If the run warns that the Blogger
   secrets are not set, or fails, report it in the summary (setup steps: blog/README.md); the post stays queued and goes
   out on a later run.

## Blog article (owner, 2026-12-24)
The blog gets a real article, not the LinkedIn text pasted in. The LinkedIn post stays short and unchanged. Read two recent posts in
`blog/posts/` (for example 2026-12-20-sdwan-eaar and 2026-12-24-aws-tgw-pbr) for the style, then write 600-900 words:
- **Opening**: two short paragraphs that set up the problem a reader recognizes, then say what the article covers. The answer comes early.
- **Body**: 5-8 `##` headings, mostly the questions an engineer would ask. Explain in full sentences and say why something matters.
  Lists only for real lists or steps. Include a comparison table and one worked example with concrete numbers or commands.
- **Ending**: a "How to start" or checks section and `## The bottom line` with a clear recommendation. No LinkedIn-style closing question.
- **Links**: 1-2 links in the text to related earlier posts, with real URLs from `blog/published.json` (status LIVE only).
- **Facts**: the same rule as the video and LinkedIn text: every product fact, number and command from a source opened today. General networking
  explanation and arithmetic are fine; label made-up examples as examples. Never invent experience, tests, customers or results for the owner.
  First person is allowed only for facts in `blog/EXPERIENCE.md`, used exactly by its rules. When the topic matches a row there, add one short
  "From my own projects" section before the bottom line and the label "From My Projects" (in the post's .json). Otherwise no "I".
  Posts with "blogOnly": true are not for LinkedIn or Buffer.
- **Voice**: plain American English, short sentences, no filler, no hype.

## Blog SEO (owner, 2026-12-21)
Goal: the Network Enthusiast posts get found on Google by engineers searching for the technology.
- **US audience (owner, 2026-12-23)**: write for US network engineers. American spelling, US search volumes (first table in
  `blog/KEYWORDS.md`), US cloud regions in examples (us-east-1, East US, us-central1), dollar costs, and US guidance where it
  applies (NIST, CISA, GAO, HIPAA, PCI DSS). Prefer topics with US relevance. Vendor facts stay exactly as the docs state them.
- **Keywords**: `blog/KEYWORDS.md` has real monthly search volumes for the topic domains. Pick the primary keyword that
  matches the post and has the most searches (prefer the short form people type: "ZTNA", "PrivateLink", "ExpressRoute",
  "Cisco SD-WAN", "Cisco ACI"). If the topic is not in the file, use the term the vendor docs use in their titles.
- **Title** starts with the primary keyword; 50-70 characters; states the stake.
- **The LinkedIn text stays exactly as posted on LinkedIn**; the blog has its own article (above). The primary keyword should appear
  naturally in the first two paragraphs and in one heading. Never stuff keywords.
- **FAQ**: 3-4 questions an engineer would type into Google about this topic ("Does ZPA need inbound firewall ports?"),
  each answered in 1-3 factual sentences from today's sources (same accuracy rules as the post).
- **Linked sources (2026-12-24 audit)**: the blog copy must link its sources. Write /home/claude/work/sources.txt with one line per
  source you opened, `exact words from the Sources line | https://page`, and pass it with `--source-links`. Only pages you opened, never
  a guessed address. The LinkedIn text itself does not change.
- **Automatic at publish time** (blog/publish.py): the post is published under the `--url-slug` phrase so its URL is short
  and keyword-rich, then given its real title; the FAQ section, a "Keep reading" list of up to 3 earlier posts (most shared
  labels first) and BlogPosting + FAQPage structured data (JSON-LD) are added. Older posts were updated once the same way
  (`SEO_VERSION` in publish.py; bump it to re-apply changes to every post).


## Not part of this pipeline: the everyday-help series (owner's rule, 2026-12-23)
`blog/home/` and `blog/posts/<date>-home-*.json` ("blogOnly": true) belong to a separate daily task: home Wi-Fi help, computer help
and new tech explained for ordinary readers. BLOG ONLY: never post, link or reuse them on LinkedIn or in Buffer, and never edit or delete them.
