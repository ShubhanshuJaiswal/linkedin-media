# "Your smallest switch sets the fabric limit": EVPN Subnet Slicing for campus BGP EVPN VXLAN fabrics.
# Sources: Cisco Blogs, Rahul Kachalia, "Beyond the Ceiling: How Customer Challenges Are Redefining EVPN for the Campus" (Nov 23, 2026);
# RFC 9135 (Integrated Routing and Bridging in EVPN); RFC 9136 (IP Prefix Advertisement in EVPN);
# IETF draft-sajassi-bess-evpn-l3-optimized-irb-04 (EVPN L3-Optimized IRB).
# Open-loop structure: hook -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the "evpn" visual (cx 0): x -6..6, y -2.4..3.0

ZONES = [{"x": 0, "y": -1.15, "w": 12.4, "h": 2.45, "color": "teal", "label": "", "fill": .12},
         {"x": 0, "y": 1.72, "w": 6.4, "h": 1.15, "color": "gold", "label": "ANCHOR GROUP", "fill": .14, "ly": .3}]
NODES = [
 {"id": "a1", "label": "ANCHOR 1", "kind": "anchor", "x": -1.6, "y": 1.7},
 {"id": "a2", "label": "ANCHOR 2", "kind": "anchor", "x": 1.6, "y": 1.7},
 {"id": "l1", "label": "LEAF 1", "kind": "leaf", "x": -4.5, "y": -0.4},
 {"id": "l2", "label": "LEAF 2", "kind": "leaf", "x": -1.5, "y": -0.4},
 {"id": "l3", "label": "LEAF 3", "kind": "leaf", "x": 1.5, "y": -0.4},
 {"id": "l4", "label": "LEAF 4", "kind": "leaf", "x": 4.5, "y": -0.4},
 {"id": "ha", "label": "HOST A", "kind": "host", "x": -4.5, "y": -1.8},
 {"id": "pr", "label": "PRINTER", "kind": "host", "x": -1.5, "y": -1.8},
 {"id": "sn", "label": "SENSOR", "kind": "host", "x": 1.5, "y": -1.8},
 {"id": "hb", "label": "HOST B", "kind": "host", "x": 4.5, "y": -1.8},
]
LINKS = [[l, a] for l in ("l1", "l2", "l3", "l4") for a in ("a1", "a2")] + [["ha", "l1"], ["pr", "l2"], ["sn", "l3"], ["hb", "l4"]]
Z = {"zones": ZONES, "nodes": NODES, "links": LINKS}

def arc(a, b, xa, xb, h, color="coral", at=0):
    return {"path": [a, [(xa + xb) / 2, h], b], "color": color, "at": at}
# traditional EVPN IRB: every leaf talks to (and holds routes for) every other leaf
MESH = [arc("l1", "l4", -4.5, 4.5, 0.95), arc("l1", "l2", -4.5, -1.5, 0.35), arc("l2", "l3", -1.5, 1.5, 0.35),
        arc("l3", "l4", 1.5, 4.5, 0.35), arc("l1", "l3", -4.5, 1.5, 0.7), arc("l2", "l4", -1.5, 4.5, 0.7)]
FULL = lambda at, col="coral": [{"x": x, "y": 0.22, "text": "ALL HOST ROUTES", "color": col, "at": at} for x in (-4.5, -1.5, 1.5, 4.5)]
LEAN = lambda at: [{"x": x, "y": 0.22, "text": "LOCAL + SLICES", "color": "teal", "at": at, "s": .27} for x in (-4.5, -1.5, 1.5, 4.5)]
SLICES = lambda at: [{"x": -1.6, "y": 2.4, "text": "SLICE A /17", "color": "gold", "at": at}, {"x": 1.6, "y": 2.4, "text": "SLICE B /17", "color": "gold", "at": at}]
PATH_A = {"path": ["ha", "l1", "a1", "l4", "hb"], "color": "teal"}
PATH_B = {"path": ["ha", "l1", "a2", "l4", "hb"], "color": "blue"}

SCENES = [
 dict(id="hook1", visual="evpn", params={**Z, "flows": MESH, "hl": {"l1": 0, "l2": 0, "l3": 0, "l4": 0},
      "marks": [{"x": -4.5, "y": 0.22, "text": "FIB WARNING", "color": "coral", "at": 0}],
      "tags": [["EVERY LEAF HOLDS EVERY HOST", "coral"]]},
      badge=None, bullets=[], q=[[2, 640, 470], [4, 640, 470]], mech=[1, "SUBNET SLICING", 2.5],
      kw=["!smallest access switch", "subnet slicing", "!renumbering", "subnet and gateway", "!everything"], lines=[
  "Your smallest access switch decides how big your E V P N fabric gets.",
  "Cisco and Meta have a fix, and it has a name: subnet slicing.",
  "Wait, slicing a subnet? Without renumbering a single host?",
  "Yes. Hosts keep their subnet and gateway. Switches just stop holding everything.",
  "So why does a small access switch hold everything today?",
 ]),
 dict(id="ceil1", visual="evpn", params={**Z, "flows": [{"path": ["hb", "l4", [0, 0.95], "l1"], "color": "coral", "at": 1},
      {"path": ["l4", [-1.5, 0.75], "l2"], "color": "coral", "at": 2}, {"path": ["l4", [3, 0.35], "l3"], "color": "coral", "at": 2}],
      "hl": {"hb": 1, "l1": 2, "l2": 2, "l3": 2}, "marks": FULL(2), "tags": [["RT-2 FOR EVERY HOST, TO EVERY LEAF", "coral"]]},
      badge="THE CEILING", warn=True, bullets=[(1, "RT-2 per local host"), (2, "Imported on every leaf"), (4, "Smallest FIB = limit")],
      q=[[5, 640, 470]], close=[0], kw=["route type 2", "MAC/IP route", "Every other leaf", "surgical tower", "!smallest leaf", "!L3-optimized IRB"], lines=[
  "Because of route type two.",
  "In symmetric I R B, from R F C ninety one thirty five, each leaf advertises a MAC/IP route for every local host.",
  "Every other leaf in that stretched subnet imports it as a host route into its I P V R F.",
  "In Cisco's hospital example, a surgical tower switch held routes for parking garage sensors.",
  "So the smallest leaf's F I B sets the size of the whole fabric.",
  "But didn't L three optimized I R B already fix this?",
 ]),
 dict(id="l3opt1", visual="evpn", params={**Z, "flows": MESH[:3], "hl": {"l1": 1},
      "marks": [{"x": -4.5, "y": -1.15, "text": "ARP / ND ENDS HERE", "color": "teal", "at": 1}] + FULL(3),
      "tags": [["LESS FLOODING, SAME HOST ROUTES", "gold"]]},
      badge="WHAT L3-OPTIMIZED IRB FIXED", bullets=[(1, "ARP / ND at first hop"), (2, "Local MACs only"), (3, "Host routes: still everywhere")],
      q=[[4, 640, 470]], close=[0], kw=["Partly", "first-hop gateway", "local hosts", "!every leaf's", "!out of the leaf"], lines=[
  "Partly.",
  "That draft terminates ARP and N D at the first-hop gateway, and removes flooding.",
  "Leaves keep MAC addresses only for their local hosts.",
  "But host routes still sit in every leaf's I P V R F. The ceiling stays.",
  "So how do you get those routes out of the leaf?",
 ]),
 dict(id="slice1", visual="evpn", params={**Z, "flows": [], "hl": {"ha": 2, "hb": 2},
      "marks": [{"x": -4.5, "y": -2.45, "text": "IN SLICE A", "color": "gold", "at": 2}, {"x": 4.5, "y": -2.45, "text": "IN SLICE B", "color": "gold", "at": 2},
                {"x": 0, "y": -2.45, "text": "HOSTS STILL SEE /16", "color": "teal", "at": 3}],
      "tags": [["/16 = SLICE A /17 + SLICE B /17", "gold"]]},
      badge="STEP 1: SLICE THE SUBNET", bullets=[(1, "/16 -> two /17s"), (2, "IPv6 /64 -> /67s"), (3, "Hosts: same prefix + GW")],
      q=[[4, 640, 470]], close=[0], kw=["internal prefixes", "/16", "/67", "Hosts never see", "!Who owns it"], lines=[
  "You cut the subnet into more-specific internal prefixes.",
  "Cisco's example: a slash sixteen becomes two slash seventeens.",
  "For I P v six, a slash sixty four splits into slash sixty seven slices.",
  "Hosts never see the slices. They keep the original prefix and gateway.",
  "But a slice is just a prefix. Who owns it?",
 ]),
 dict(id="anchor1", visual="evpn", params={**Z, "zones": [ZONES[0], {**ZONES[1], "label": ""}], "flows": [{"path": ["a1", "l1"], "color": "gold", "at": 1}, {"path": ["a1", "l4"], "color": "gold", "at": 1},
      {"path": ["a2", "l2"], "color": "gold", "at": 1}, {"path": ["a2", "l3"], "color": "gold", "at": 1}],
      "hl": {"a1": 0, "a2": 0}, "marks": SLICES(1), "tags": [["ANCHORS ADVERTISE SLICES AS RT-5", "gold"]]},
      badge="STEP 2: ANCHOR GROUPS", bullets=[(1, "Slice prefix as RT-5"), (2, "Imports its slices only"), (3, "Two devices per group")],
      q=[[4, 640, 470]], close=[0], kw=["aggregation", "route type 5", "own slices", "either", "!right host routes"], lines=[
  "Anchor groups: redundant switches, typically at the aggregation layer.",
  "Each group advertises its slice prefixes as route type five, I P prefix routes, from R F C ninety one thirty six.",
  "It imports host routes only for its own slices, and discovers unknown hosts for them.",
  "With two devices per group, either can carry the load.",
  "But how do the right anchors get the right host routes?",
 ]),
 dict(id="rt1", visual="evpn", params={**Z, "flows": [{"path": ["ha", "l1", "a1"], "color": "teal", "at": 1}, {"path": ["hb", "l4", "a2"], "color": "blue", "at": 2}],
      "hl": {"l1": 1, "l4": 2}, "marks": [{"x": -3.3, "y": 0.75, "text": "RT-2 + RT SLICE A", "color": "teal", "at": 1},
      {"x": 3.3, "y": 0.75, "text": "RT-2 + RT SLICE B", "color": "blue", "at": 2}], "tags": [["ONE ROUTE TARGET PER SLICE", "teal"]]},
      badge="STEP 3: ROUTE TARGET PER SLICE", bullets=[(1, "Tag RT-2 with slice RT"), (2, "Serving anchors import"), (3, "Other leaves: ignore")],
      q=[[4, 640, 470]], close=[0], kw=["Route targets", "route type 2", "install it", "ignore", "!left in the leaf"], lines=[
  "Route targets.",
  "Each leaf tags a local host's route type two with its slice's route target.",
  "So only the anchors serving that slice install it.",
  "Every other access leaf can ignore it.",
  "So what's actually left in the leaf?",
 ]),
 dict(id="lean1", visual="evpn", params={**Z, "flows": [], "hl": {"l1": 1, "l2": 1, "l3": 1, "l4": 1}, "marks": LEAN(1),
      "tags": [["LEAF: LOCAL HOSTS + ONE ROUTE PER SLICE", "teal"]]},
      badge="THE LEAN LEAF", bullets=[(2, "200,000 endpoints"), (2, "100 leaves, 2 slices"), (3, "~100x less remote state")],
      q=[[5, 640, 470]], close=[0], kw=["Two things", "one route per slice", "illustrative", "100-fold", "!FIB costs", "!remote host"], lines=[
  "Two things.",
  "Its own local hosts, plus one route per slice.",
  "Cisco's illustrative math: two hundred thousand endpoints, a hundred access leaves, two slices.",
  "Roughly a hundred-fold reduction in remote host state per leaf.",
  "Cisco notes it assumes even distribution, and F I B costs vary by platform.",
  "So how does a packet find a remote host now?",
 ]),
 dict(id="path1", visual="evpn", params={**Z, "flows": [{**PATH_A, "at": 2}, {**PATH_B, "at": 3}], "hl": {"ha": 1, "l1": 2, "a1": 3, "a2": 3, "hb": 3},
      "marks": [{"x": -4.5, "y": 0.22, "text": "SLICE B /17 VIA ANCHORS", "color": "gold", "at": 2}], "tags": [["LONGEST MATCH, THEN ECMP", "teal"]]},
      badge="THE PACKET PATH", bullets=[(2, "Leaf: slice route only"), (3, "ECMP across anchors"), (4, "Ready at first packet")],
      q=[[5, 640, 470]], close=[0], kw=["Longest prefix match", "same subnet", "slice prefix", "ECMP", "first packet", "!anchor dies"], lines=[
  "Longest prefix match.",
  "Host A sends to host B, on another leaf, in the same subnet.",
  "Leaf one has no host route for B, only the slice prefix that covers it.",
  "It load-shares with E C M P across that slice's anchors, and the anchor delivers to the right leaf.",
  "B G P programs it all before traffic flows, so it's ready from the first packet.",
  "But what happens if an anchor dies?",
 ]),
 dict(id="fail1", visual="evpn", params={**Z, "flows": [{**PATH_B, "at": 1}], "hl": {"a2": 1}, "down": {"a1": 1}, "downLabel": "FAILED",
      "marks": [{"x": 0, "y": 0.75, "text": "WITHDRAW SLICE ROUTE", "color": "coral", "at": 2}], "tags": [["GROUP COVERS · ROUTE WITHDRAWN", "gold"]]},
      badge="WHEN AN ANCHOR FAILS", warn=True, bullets=[(1, "Peer carries the load"), (2, "Group down: withdraw"), (2, "No unusable anchor")],
      q=[[3, 640, 470]], close=[0], kw=["covers it", "carries the load", "withdraws", "!else changes"], lines=[
  "The group covers it.",
  "If one device fails, the other carries the load.",
  "If a whole group can't serve a slice, it withdraws the slice route.",
  "So what else changes once leaves stop holding everything?",
 ]),
 dict(id="more1", visual="evpn", params={**Z, "flows": [{"path": ["l1", "a1"], "color": "teal", "at": 1, "tunnel": True}, {"path": ["l4", "a2"], "color": "teal", "at": 1, "tunnel": True},
      {"path": ["l2", "a1"], "color": "teal", "at": 1, "tunnel": True}, {"path": ["l3", "a2"], "color": "teal", "at": 1, "tunnel": True}],
      "hl": {"a1": 1, "a2": 1}, "marks": [{"x": 0, "y": -2.45, "text": "ONLY THE ANYCAST GATEWAY MAC", "color": "teal", "at": 3}],
      "tags": [["TUNNELS: LEAF TO ANCHOR, NOT FULL MESH", "teal"]]},
      badge="WHAT ELSE CHANGES", bullets=[(1, "Leaf-to-anchor tunnels"), (2, "No network-wide flooding"), (3, "No remote MAC learning")],
      q=[[4, 640, 470]], close=[0], kw=["Three things", "leaf to anchor", "flooding", "anycast gateway", "!Not yet"], lines=[
  "Three things.",
  "V X LAN tunnels follow leaf to anchor, not every leaf to every leaf.",
  "Network-wide flooding is gone. Bridging stays only for non-I P or T T L one traffic.",
  "No remote MAC learning for I P endpoints: wired and wireless hosts only see the anycast gateway MAC.",
  "So can you switch it on tomorrow? Not yet.",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["Not shipping yet", "Size the anchors", "FIB is per model", "One subnet a time"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]], close=[0],
      kw=["Four checks", "Field trials", "anchors", "model", "draft", "!the pattern"], lines=[
  "Four checks.",
  "One: timing. Field trials start in January twenty twenty seven; I O S X E twenty seven point one point one is planned for March or April, on selected Catalyst nine thousand switches.",
  "Two: state moves to the anchors. Size them, and add groups as the campus grows.",
  "Three: the hundred-fold figure is a model. Check F I B scale for your platforms.",
  "Four: it's an I E T F draft, still open for feedback. Adopt one subnet at a time.",
  "Now step back. Did you notice the pattern?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Slice the subnet", "Anchor each slice", "Tag by slice RT", "Leaf: local + slices"]},
      badge="THE WHOLE PATH", bullets=[], close=[0], kw=["off the smallest switch", "Slice", "Anchor", "by slice", "distributing state"], lines=[
  "Every step moved state off the smallest switch.",
  "Slice the subnet into internal prefixes.",
  "Anchor each slice on a redundant group.",
  "Tag host routes by slice, so leaves keep only local hosts and slice routes.",
  "In Cisco's words: scale comes from distributing state, not from buying bigger switches.",
 ]),
 dict(id="end1", visual="evpn", params={**Z, "flows": [{**PATH_A, "at": 0}, {**PATH_B, "at": 0}], "hl": {"a1": 0, "a2": 0}, "marks": LEAN(0),
      "tags": [["EACH LEAF HOLDS WHAT IT SERVES", "teal"]]},
      badge="THE TAKEAWAY", bullets=[], kw=["smallest switch", "what it serves", "access-switch"], close=[1], lines=[
  "So, does your smallest switch have to cap your fabric?",
  "Not if each leaf holds only what it serves.",
  "What fills your access-switch F I B today? Tell me in the comments.",
 ]),
]

BLOG = {"title": "EVPN SUBNET SLICING", "subtitle": "Campus EVPN: each leaf holds only what it serves",
        "before": "TODAY: every leaf holds every host route", "after": "SLICED: local hosts + one route per slice",
        "before_scene": "ceil1", "after_scene": "path1",
        "credit": "Based on: Beyond the Ceiling: Redefining EVPN for the Campus, Cisco"}

CREDIT = "Based on: Beyond the Ceiling: How Customer Challenges Are Redefining EVPN for the Campus, Cisco Blogs"
CREDIT_SCENES = ["hook1", "ceil1", "l3opt1", "slice1", "anchor1", "rt1", "lean1", "path1", "fail1", "more1", "end1"]

HOOK = {"tag": "CAMPUS EVPN", "line1": "YOUR SMALLEST SWITCH", "line2": "SETS THE FABRIC LIMIT", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
    for s in SCENES:
        print(s["id"], "| opens:", s["lines"][-1])
