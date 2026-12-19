# "How do you escape a dying link in seconds, not an hour?": Cisco Catalyst SD-WAN Enhanced Application-Aware Routing (EAAR)
# as an SD-WAN design scenario (voice on a slowly degrading transport).
# Sources: Cisco Catalyst SD-WAN Policies Configuration Guide, IOS XE Catalyst SD-WAN 17.x, "Enhanced application-aware routing";
# Cisco Catalyst SD-WAN Policies Configuration Guide 26.x "SLA" (AAR, updated Oct 21, 2026); Cisco SD-WAN Application-Aware Routing
# Deployment Guide (CVD); Cisco Community knowledge base "Enhanced Application-Aware Routing" (Cisco, Sep 26, 2023);
# Release Notes for Cisco Catalyst SD-WAN 26.2.x (Link SLA Change Report).
# Open-loop structure: hook question -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the "sdwan" visual (cx 0): x -6..6, y -2.4..3.0. New HUD builder: sla (SLA table / poll windows).

ZONES = [{"x": -4.5, "y": 0.1, "w": 2.9, "h": 1.5, "color": "blue", "label": "BRANCH"},
         {"x": 4.5, "y": -0.55, "w": 2.9, "h": 2.8, "color": "teal", "label": ""}]
NODES = [
 {"id": "ctl", "label": "CONTROLLER", "kind": "ctrl", "x": 0.0, "y": 2.45},
 {"id": "br", "label": "BRANCH EDGE", "kind": "wedge", "x": -4.5, "y": 0.1},
 {"id": "mpls", "label": "MPLS", "kind": "wan", "x": 0.0, "y": 1.0},
 {"id": "inet", "label": "INTERNET", "kind": "wan", "x": 0.0, "y": -1.0},
 {"id": "hub", "label": "DC HUB EDGE", "kind": "dchub", "x": 4.5, "y": 0.1},
 {"id": "app", "label": "VOICE / APPS", "kind": "apps", "x": 4.5, "y": -1.35},
]
LINKS = [["br", "mpls", "tunnel"], ["mpls", "hub", "tunnel"], ["br", "inet", "tunnel"], ["inet", "hub", "tunnel"],
         ["br", "ctl", "ctrl"], ["hub", "ctl", "ctrl"], ["hub", "app"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}
VI = ["br", "inet", "hub", "app"]          # voice via Internet
VM = ["br", "mpls", "hub", "app"]          # voice via MPLS
PI = ["br", [-2.2, -0.75], "inet", [2.2, -0.75], "hub"]   # probes along the Internet tunnel
PM = ["br", [-2.2, 0.75], "mpls", [2.2, 0.75], "hub"]     # probes along the MPLS tunnel
LOSS = lambda at: {"x": 0.0, "y": -1.7, "text": "LOSS RISING", "color": "coral", "at": at}

SCENES = [
 dict(id="hook1", visual="sdwan", params={**G, "flows": [{"path": VI, "color": "coral", "at": 0}, {"path": PM, "color": "gold", "at": 0}],
      "hl": {"inet": 0}, "marks": [LOSS(0)], "tags": [["VOICE ON A DEGRADING LINK", "coral"]]},
      badge=None, bullets=[], q=[[2, 640, 470], [4, 640, 470]], mech=[1, "ENHANCED AAR", 2.5],
      kw=["!dying link", "enhanced application-aware routing", "reroute", "!60 minutes", "hour"], lines=[
  "How do you escape a dying link in seconds, not an hour?",
  "Cisco's answer has a name: enhanced application-aware routing.",
  "Wait, an hour? Doesn't S D-WAN already reroute around bad links?",
  "It does. But with default timers, Cisco documents up to sixty minutes for a slowly degrading circuit.",
  "So where does that hour come from?",
 ]),
 dict(id="aar1", visual="sdwan", params={**G, "flows": [{"path": PI, "color": "gold", "at": 1}, {"path": PM, "color": "gold", "at": 1},
      {"path": ["ctl", "br"], "color": "teal", "at": 3}], "hl": {"br": 1, "ctl": 3},
      "marks": [{"x": -2.3, "y": 1.35, "text": "BFD 1/s", "color": "gold", "at": 1, "s": .26}, {"x": -2.3, "y": -1.35, "text": "BFD 1/s", "color": "gold", "at": 1, "s": .26}],
      "tags": [["EVERY TUNNEL IS PROBED", "gold"]]},
      badge="HOW AAR DECIDES", bullets=[(1, "BFD hello: 1 s"), (2, "Loss · latency · jitter"), (3, "Policy via OMP")],
      q=[[4, 640, 470]], close=[0], kw=["decides", "BFD", "averages", "SLA class", "!bad"], lines=[
  "Start with how application-aware routing decides.",
  "Every edge runs B F D across every tunnel, one hello per second by default.",
  "From those probes, it averages loss, latency and jitter for each path.",
  "The controller pushes an app-route policy over O M P that maps each application to an S L A class.",
  "But how does the edge decide that a path is bad?",
 ]),
 dict(id="sla1", visual="sla", params={"title": "APP-ROUTE CHECK · ONE VOICE FLOW", "note": "Default thresholds from 17.15.1a",
      "cls": {"name": "Voice-And-Video", "th": [["LOSS", "2 %"], ["LATENCY", "300 ms"], ["JITTER", "60 ms"]]},
      "rows": [{"name": "INTERNET", "at": 2, "cells": ["bad", "ok", "ok"], "verdict": "OUT OF SLA", "color": "coral"},
               {"name": "MPLS", "at": 3, "cells": ["ok", "ok", "ok"], "verdict": "MEETS SLA", "color": "teal"}]},
      badge=None, bullets=[], q=[[5, 1180, 96]], close=[0],
      kw=["SLA class", "2%", "!Internet", "MPLS", "strict", "!slow"], lines=[
  "It compares each path against the S L A class.",
  "For voice and video, the default class in recent releases allows two percent loss, three hundred milliseconds of latency and sixty milliseconds of jitter.",
  "Here the Internet path goes over on loss, so it drops out of the S L A.",
  "MPLS meets all three, so the voice flow moves there.",
  "If no path meets the class, traffic goes to a backup preferred color, or, with strict, it's dropped.",
  "So the logic is simple. Why is the reaction so slow?",
 ]),
 dict(id="win1", visual="sla", params={"title": "DEFAULT AAR · THE AVERAGING WINDOW", "note": "BFD-based, defaults",
      "win": [{"label": "POLL INTERVAL 10 MIN · MULTIPLIER 6", "n": 6, "unit": "10 min", "total": "60 MIN", "color": "coral", "at": 1, "speed": 1.0}]},
      badge=None, bullets=[], q=[[4, 1180, 96]], close=[0],
      kw=["averaging window", "10 minutes", "!60 minutes", "!an hour", "!BFD timers"], lines=[
  "Because of the averaging window.",
  "By default, the poll interval is ten minutes, and the edge looks at the last six of them.",
  "Cisco's own math: one probe per second, times six hundred seconds, times six. That's sixty minutes.",
  "For a slowly degrading circuit, Cisco puts default convergence at ten minutes to an hour.",
  "So why not just shrink the B F D timers?",
 ]),
 dict(id="bfd1", visual="sdwan", params={**G, "flows": [{"path": VI, "color": "coral", "at": 0}, {"path": PI, "color": "gold", "at": 1}],
      "hl": {"inet": 0}, "marks": [LOSS(0), {"x": -2.3, "y": -1.35, "text": "FEW SAMPLES", "color": "gold", "at": 2, "s": .26}],
      "tags": [["PROBES SIT BESIDE THE TRAFFIC", "gold"]]},
      badge="WHY NOT FASTER TIMERS?", warn=True, bullets=[(1, "Aggressive: load"), (2, "Few samples: false alarms"), (3, "Probe ≠ real traffic")],
      q=[[4, 640, 470]], close=[0], kw=["trade-off", "device performance", "!false positives", "side", "itself"], lines=[
  "Because Cisco documents a trade-off.",
  "The deployment guide warns that aggressive B F D timers can hurt device performance.",
  "And the configuration guide says short poll intervals with few samples can cause false positives.",
  "B F D is a probe running on the side of your traffic, one packet per second.",
  "So what if the edge measured the traffic itself?",
 ]),
 dict(id="inline1", visual="sdwan", params={**G, "flows": [{"path": VI, "color": "teal", "at": 1, "tunnel": True}, {"path": VM, "color": "teal", "at": 1, "tunnel": True}],
      "hl": {"br": 1, "hub": 3},
      "marks": [{"x": -2.3, "y": -1.35, "text": "IPSEC SEQ #", "color": "teal", "at": 1, "s": .26}, {"x": -2.3, "y": 1.35, "text": "12 B TIMESTAMP", "color": "gold", "at": 2, "s": .26},
                {"x": 2.3, "y": 1.35, "text": "REPORT VIA BFD", "color": "blue", "at": 3, "s": .26}],
      "tags": [["MEASURE THE REAL PACKETS", "teal"]]},
      badge="ENHANCED AAR: INLINE DATA", bullets=[(1, "Loss: IPsec sequence #"), (2, "Latency: timestamps"), (3, "Both edges report")],
      q=[[4, 640, 470]], close=[0], kw=["enhanced AAR", "sequence numbers", "12 bytes", "reports", "!How small"], lines=[
  "That's what enhanced A A R does.",
  "Cisco's knowledge base explains it: loss is counted from I P sec sequence numbers on the real packets in the tunnel.",
  "Latency uses timestamp metadata, twelve bytes, added to packets sampled about every hundred milliseconds.",
  "The receiving edge reports what it saw back to the sender over B F D.",
  "Far more samples, so the window can shrink. How small?",
 ]),
 dict(id="win2", visual="sla", params={"title": "POLL WINDOW · DEFAULT VS ENHANCED", "note": "Enhanced AAR defaults",
      "win": [{"label": "DEFAULT AAR · 10 MIN × 6", "n": 6, "unit": "10 min", "total": "60 MIN", "color": "coral", "at": 0, "speed": .35},
              {"label": "ENHANCED AAR · 10 S × 6", "n": 6, "unit": "10 s", "total": "60 S", "color": "teal", "at": 1, "speed": .12}]},
      badge=None, bullets=[], q=[[4, 1180, 96]], close=[0],
      kw=["10 seconds", "60-second", "minimum", "!best case", "!flaps"], lines=[
  "Just ten seconds, by default.",
  "Poll every ten seconds, look at six of them: a sixty-second window instead of sixty minutes.",
  "S L A updates and switchover happen at a minimum interval of ten seconds.",
  "And Cisco is careful here: ten seconds is a best case, not a guaranteed convergence time.",
  "But fast switching has a risk. What if the link flaps?",
 ]),
 dict(id="damp1", visual="sdwan", params={**G, "flows": [{"path": VM, "color": "teal", "at": 0}, {"path": PI, "color": "gold", "at": 1}],
      "hl": {"mpls": 0, "inet": 1}, "marks": [{"x": 0.0, "y": -1.7, "text": "DAMPENED", "color": "gold", "at": 1}],
      "tags": [["LEAVE FAST · RETURN SLOW", "teal"]]},
      badge="SLA DAMPENING", bullets=[(1, "Must stay healthy"), (2, "Default wait: 120 s"), (2, "Aggressive: 20 min")],
      q=[[3, 640, 470]], close=[0], kw=["dampening", "wait", "20-minute", "!pace"], lines=[
  "That's what S L A dampening is for.",
  "A tunnel that meets its S L A again has to wait before it returns to the S L A buckets.",
  "The default wait is a hundred and twenty seconds, and in aggressive mode Cisco's table lists a twenty minute dampening window.",
  "So traffic leaves fast and comes back slowly. Which pace fits your network?",
 ]),
 dict(id="modes1", visual="sla", params={"title": "ENHANCED AAR MODES", "note": "Poll interval × multiplier · dampening", "gap": 128,
      "win": [{"label": "AGGRESSIVE · DAMPENING 20 MIN", "n": 6, "unit": "10 s", "total": "10-60 S", "color": "coral", "at": 1, "speed": .15},
              {"label": "MODERATE · DAMPENING 40 MIN", "n": 5, "unit": "60 s", "total": "60-300 S", "color": "gold", "at": 2, "speed": .15},
              {"label": "CONSERVATIVE · DAMPENING 60 MIN", "n": 6, "unit": "300 s", "total": "300-1800 S", "color": "teal", "at": 3, "speed": .15}]},
      badge=None, bullets=[], q=[[4, 1180, 96]], close=[0],
      kw=["three modes", "Aggressive", "Moderate", "Conservative", "!Not quite"], lines=[
  "Cisco's guide lists three modes.",
  "Aggressive: poll every ten seconds, multiplier six, twenty minutes of dampening.",
  "Moderate: sixty seconds, multiplier five, forty minutes.",
  "Conservative: three hundred seconds, multiplier six, sixty minutes.",
  "So you pick a mode and you're done? Not quite.",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["Enable both ends", "17.12.1a / 20.12.1", "Local vs WAN loss", "Review SLA changes"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]], close=[0],
      kw=["four checks", "!off by default", "17.12.1a", "ignore local loss", "Link SLA Change Report", "!path"], lines=[
  "There are four checks first.",
  "One: it's off by default, and it's dual-ended. If the far edge doesn't run it, the tunnel falls back to B F D measurements.",
  "Two: you need I O S X E seventeen twelve one a and Manager twenty twelve one, or later.",
  "Three: by default, loss includes local Q o S queue drops. Use ignore local loss if those shouldn't move traffic.",
  "Four: watch what it does. Release twenty six point two adds a Link S L A Change Report showing whether loss, latency or jitter caused each change.",
  "Now step back. Did you notice the path we took?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Probe every path", "Compare to SLA", "Shrink the window", "Return slowly"]},
      badge="THE WHOLE PATH", bullets=[], close=[0], kw=["one voice flow", "Measure", "SLA class", "real traffic", "slower"], lines=[
  "We followed one voice flow.",
  "Measure every path.",
  "Compare it with the S L A class.",
  "Shrink the window from an hour to a minute, by measuring real traffic.",
  "And make the return slower than the escape.",
 ]),
 dict(id="end1", visual="sdwan", params={**G, "flows": [{"path": VM, "color": "teal", "at": 0}, {"path": PI, "color": "gold", "at": 0}],
      "hl": {"mpls": 0}, "marks": [{"x": 0.0, "y": -1.7, "text": "OUT OF SLA", "color": "coral", "at": 0}],
      "tags": [["SECONDS, NOT AN HOUR", "teal"]]},
      badge="THE TAKEAWAY", bullets=[], kw=["dying link", "traffic you're sending", "poll interval"], close=[1], lines=[
  "So, how do you escape a dying link in seconds, not an hour?",
  "Measure the traffic you're sending, not only the probes beside it.",
  "What poll interval runs on your edges today? Tell me in the comments.",
 ]),
]

BLOG = {"title": "SECONDS, NOT AN HOUR", "subtitle": "SD-WAN Enhanced Application-Aware Routing",
        "before": "DEFAULT AAR: voice stays on a degrading link", "after": "ENHANCED AAR: moved on inline data",
        "before_scene": "bfd1", "after_scene": "damp1",
        "credit": "Based on: Catalyst SD-WAN Policies Configuration Guide (AAR, Enhanced AAR), Cisco"}

CREDIT = "Based on: Catalyst SD-WAN Policies Configuration Guide (AAR, Enhanced AAR) and AAR Deployment Guide, Cisco"
CREDIT_SCENES = ["hook1", "aar1", "sla1", "win1", "bfd1", "inline1", "win2", "damp1", "modes1", "end1"]

HOOK = {"tag": "CISCO SD-WAN · AAR", "line1": "DEGRADING LINK?", "line2": "UP TO 1 HOUR TO MOVE", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
