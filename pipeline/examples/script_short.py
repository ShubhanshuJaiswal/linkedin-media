# Day 1 Short (vertical, ~50 s). Facts only from script.py sources.
import sys; sys.path.insert(0, "/home/claude/work")
from script import OLD_NODES, OLD_LINKS, NEW_NODES, NEW_LINKS
SCENES = [
 dict(id="sh1", visual="net", params={"nodes": OLD_NODES, "links": OLD_LINKS, "theme": "split",
      "flows": [{"path": ["h1", "l2", "s1", "l1", "e1", "l1", "s2", "l4", "bm"], "color": "coral", "at": 0}], "hl": {"e1": 1}}, badge="THE DETOUR", warn=True, bullets=[], lines=[
  "Your NSX edge nodes are about to lose their biggest job.",
  "Today, traffic leaving the virtual network funnels through them.",
  "Extra servers, a central choke point, and VLANs stitched by hand.",
 ]),
 dict(id="sh2", visual="net", params={"nodes": NEW_NODES, "links": NEW_LINKS, "theme": "unified",
      "bgp": [["rc", "l4"]], "bgpAt": 0, "flows": [{"path": ["h1", "l2", "s1", "l4", "bm"], "color": "teal", "at": 1, "tunnel": True}]}, badge="VCF 9.1", bullets=[(0, "MP-BGP EVPN peering")], lines=[
  "In VCF nine point one, the route controller peers with your fabric using standard EVPN.",
  "The ESXi host sends VXLAN straight into the fabric. No edge VM in the path.",
 ]),
 dict(id="sh3", visual="routes", params={"left": "VCF", "right": "FABRIC", "lr": ["Type 5 · /32 per VM", "Next hop: ESXi TEP"], "rl": ["Type 5 · default"], "lrAt": 0, "rlAt": 1}, badge="TYPE 5 ROUTES", bullets=[], lines=[
  "Every workload becomes a type five host route, so the fabric knows exactly where it lives.",
  "And each VCF transit gateway maps one to one to a layer three VNI.",
 ]),
 dict(id="sh4", visual="ctanet", params={"label": "FULL BREAKDOWN", "sub": "5-MIN VIDEO ON MY PROFILE"}, badge=None, bullets=[], lines=[
  "But there's one design check that catches most teams out, and it isn't routing.",
  "I walk through it in today's five minute breakdown. Follow so you catch it.",
 ]),
]
if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]))
