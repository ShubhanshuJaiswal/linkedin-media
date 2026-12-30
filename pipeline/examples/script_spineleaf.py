# "What one spine failure really costs": spine-and-leaf (folded Clos) sizing as a data center design scenario.
# Sources: Cisco "Massively Scalable Data Center Network Fabric Design and Operation White Paper" (updated Oct 20, 2026):
# Example 1 leaf 48x25G down / 8x100G up = 1.5:1, one uplink per spine, ECMP hashing, eBGP (RFC 7938) ASN schemes;
# RFC 7938 (paths between ToRs = number of Tier 1 devices; non-blocking if M >= N, else oversubscribed by N/M);
# Cisco Nexus 9000 NX-OS 10.6(2)F release notes (Link-State Tracking).
# Image only (no video since 2026-12-28). Builder: acipbr (spines + leaves + endpoints, "down" marks a failed spine).

def M(x, y, text, color, at, s=.22): return {"x": x, "y": y, "text": text, "color": color, "at": at, "s": round(s * 1.3, 3)}

LEAVES = [{"id": f"l{i+1}", "label": f"LEAF {i+1}", "kind": "leaf", "x": x, "y": 0.05} for i, x in enumerate([-4.5, -1.5, 1.5, 4.5])]
HOSTS = [{"id": f"h{i+1}", "label": "SERVERS", "kind": "host", "x": x, "y": -1.6} for i, x in enumerate([-4.5, -1.5, 1.5, 4.5])]

# Before: two spines, one fails -> every leaf loses half its uplinks.
SP2 = [{"id": "s1", "label": "SPINE 1", "kind": "spine", "x": -2.2, "y": 1.7},
       {"id": "s2", "label": "SPINE 2", "kind": "spine", "x": 2.2, "y": 1.7}]
G2 = {"nodes": SP2 + LEAVES + HOSTS,
      "links": [[s["id"], l["id"]] for s in SP2 for l in LEAVES] + [[f"l{i}", f"h{i}"] for i in range(1, 5)]}

# After: eight spines (Cisco Example 1: one uplink from each leaf to each of 8 spines), one fails -> 1/8 of uplinks.
SP8 = [{"id": f"s{i+1}", "label": f"S{i+1}", "kind": "spn", "x": round(-5.25 + i * 1.5, 2), "y": 1.7} for i in range(8)]
G8 = {"nodes": SP8 + LEAVES + HOSTS,
      "links": [[s["id"], l["id"]] for s in SP8 for l in LEAVES] + [[f"l{i}", f"h{i}"] for i in range(1, 5)]}

CREDIT_TXT = "Based on: Cisco MSDC Fabric Design and Operation White Paper; RFC 7938"

SCENES = [
 dict(id="two", visual="acipbr", params={**G2, "down": {"s2": 0}, "downLabel": "DOWN",
      "flows": [{"path": ["h1", "l1", "s1", "l4", "h4"], "color": "coral", "at": 0},
                {"path": ["h2", "l2", "s1", "l3", "h3"], "color": "coral", "at": 1}],
      "hl": {"s1": 0},
      "marks": [M(-4.6, 1.7, "ALL TRAFFIC HERE", "coral", 0), M(0.0, 0.9, "EVERY LEAF: -50% UPLINK", "coral", 1)]},
      badge="2 SPINES", warn=True, bullets=[], lines=[
  "Two spines, and one fails.",
  "Every leaf loses half of its uplink bandwidth at once.",
  "Everything now crosses the one spine that is left.",
 ]),
 dict(id="eight", visual="acipbr", params={**G8, "down": {"s3": 0}, "downLabel": "DOWN",
      "flows": [{"path": ["h1", "l1", "s1", "l4", "h4"], "color": "teal", "at": 0},
                {"path": ["h2", "l2", "s5", "l3", "h3"], "color": "teal", "at": 0},
                {"path": ["h3", "l3", "s7", "l1", "h1"], "color": "teal", "at": 1}],
      "marks": [M(-3.0, -0.78, "7 OF 8 PATHS LEFT", "teal", 0), M(3.0, -0.78, "1.5:1 -> ~1.71:1", "gold", 1)]},
      badge="8 SPINES", bullets=[], lines=[
  "Eight spines, and one fails.",
  "Each leaf loses one of eight uplinks, and ECMP spreads flows over the other seven.",
  "Oversubscription moves from one point five to one, to about one point seven one to one.",
 ]),
]

BLOG = {"title": "WHAT ONE SPINE COSTS", "subtitle": "Spine and leaf architecture sizing",
        "before": "2 spines: one failure = half the uplinks", "after": "8 spines: one failure = 1/8 of uplinks",
        "before_scene": "two", "after_scene": "eight",
        "credit": "Based on: Cisco MSDC Fabric Design and Operation White Paper; RFC 7938"}

CREDIT = CREDIT_TXT
CREDIT_SCENES = ["two", "eight"]
