# "On-prem to every VPC without a peering mesh": Google Cloud Network Connectivity Center (NCC) dynamic route exchange
# between hybrid spokes in a routing VPC and VPC spokes, as a design scenario. ~5 min.
# Sources: Google Cloud Architecture Center "Cross-Cloud Network inter-VPC connectivity using Network Connectivity Center";
# NCC docs "Route exchange with VPC spokes" (dynamic-route-exchange-with-vpc-spokes), "NCC overview", "VPC spokes overview";
# NCC release notes, December 10, 2026 (hybrid spokes in a different project, Preview; multiple routing VPC networks + PSC note).
# Open-loop structure (house style since 2026-12-10).
# Layout for the "cloudhub" visual (cx 0): x -6..6, y -2.4..3.0

ZONES = [{"x": -4.65, "y": -0.05, "w": 2.7, "h": 3.3, "color": "blue", "label": "ON-PREM"},
         {"x": -1.35, "y": -0.05, "w": 3.0, "h": 3.3, "color": "teal", "label": "ROUTING VPC"},
         {"x": 4.35, "y": -0.45, "w": 3.0, "h": 3.5, "color": "coral", "label": "WORKLOAD VPCS"}]
NODES = [
 {"id": "dc", "label": "ON-PREM ROUTER", "kind": "onprem", "x": -4.65, "y": -0.3},
 {"id": "cr", "label": "CLOUD ROUTER", "kind": "ctrl", "x": -1.35, "y": 0.85},
 {"id": "hy", "label": "HYBRID SPOKE", "kind": "tgw", "x": -1.35, "y": -0.95},
 {"id": "hub", "label": "NCC HUB", "kind": "hub", "x": 1.45, "y": 0.45},
 {"id": "vA", "label": "VPC SPOKE A", "kind": "vnet", "x": 4.35, "y": 0.55},
 {"id": "vB", "label": "VPC SPOKE B", "kind": "vnet", "x": 4.35, "y": -0.5},
 {"id": "vC", "label": "VPC SPOKE C", "kind": "vnet", "x": 4.35, "y": -1.65},
]
LINKS = [["dc", "hy", "tunnel"], ["dc", "cr", "ctrl"], ["cr", "hy", "ctrl"], ["hy", "hub"], ["hub", "vA"], ["hub", "vB"], ["hub", "vC"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}

R_IN = ["dc", "cr", "hy", "hub"]
R_A, R_B, R_C = ["hub", "vA"], ["hub", "vB"], ["hub", "vC"]
DATA_B = ["dc", "hy", [1.4, -1.0], "vB"]
DATA_C = ["vC", [1.4, -1.55], "hy", "dc"]
R_OUT = ["vA", "hub", "hy", "cr", "dc"]


def flows(*specs):
    return [{"path": p, "color": c, "at": a} for p, c, a in specs]


SCENES = [
 dict(id="hook1", visual="cloudhub", params={**G, "flows": flows((R_IN, "gold", 0), (R_A, "gold", 0), (R_B, "gold", 0), (R_C, "gold", 0), (DATA_B, "teal", 0)),
      "hl": {"hub": 0, "dc": 0}, "tags": [["PEERINGS BETWEEN SPOKES: 0", "coral"]]},
      badge=None, bullets=[], q=[[2, 640, 470]], mech=[1, "DYNAMIC ROUTE EXCHANGE", 2.5],
      kw=["peering mesh", "dynamic route exchange", "!what does that mean", "one hub"], lines=[
  "How does on-prem reach every V P C without a peering mesh?",
  "Google Cloud calls the answer dynamic route exchange.",
  "Wait, what does that mean? Who exchanges what?",
  "Your on-prem routes and your V P C subnets meet at one hub, and the hub hands them out.",
 ]),
 dict(id="parts1", visual="cloudhub", params={**G, "hl": {"cr": 1, "hy": 1, "vA": 2, "vB": 2, "vC": 2, "hub": 3}},
      badge="THE PIECES", bullets=[(1, "Routing VPC: hybrid spokes"), (3, "Hub: control plane")],
      q=[[4, 640, 470]], kw=["Cross-Cloud Network", "routing VPC", "VPC spokes", "control plane", "!first route"], close=[0], lines=[
  "Which hub? Google's Cross-Cloud Network reference architecture draws it with three kinds of network.",
  "A routing V P C holds your hybrid spokes: Interconnect VLAN attachments, H A V P N tunnels, or router appliance virtual machines.",
  "Your workload V P Cs join the same hub as V P C spokes, even from other projects.",
  "And the N C C hub itself is a global control plane that learns and distributes routes.",
  "So where does the first route come from?",
 ]),
 dict(id="in1", visual="cloudhub", params={**G, "flows": flows((["dc", "cr"], "gold", 1), (["cr", "hy", "hub"], "gold", 2)),
      "hl": {"cr": 1, "hy": 2}, "tags": [["STEP 1: LEARN", "gold"]]},
      badge="STEP 1: LEARN", bullets=[(1, "BGP to Cloud Router"), (3, "MED: prefer local")],
      q=[[4, 640, 470]], kw=["on-prem", "BGP", "hub", "MED", "!no Cloud Router"], close=[0], lines=[
  "From on-prem.",
  "Cloud Routers in the routing V P C learn your on-prem prefixes over B G P, through the hybrid spokes.",
  "The hybrid spokes then send those dynamic routes to the hub.",
  "In the reference design, on-prem routers also set B G P MED, so each location prefers its local path.",
  "But the workload V P Cs have no Cloud Router at all. How do they learn anything?",
 ]),
 dict(id="prog1", visual="cloudhub", params={**G, "flows": flows((R_A, "gold", 1), (R_B, "gold", 1), (R_C, "gold", 1)),
      "hl": {"hub": 1, "vA": 2, "vB": 2, "vC": 2}, "tags": [["STEP 2: DISTRIBUTE", "gold"]]},
      badge="STEP 2: DISTRIBUTE", bullets=[(1, "NCC dynamic routes"), (2, "Read-only hub table")],
      q=[[4, 640, 470]], kw=["hub does it", "NCC dynamic routes", "read-only", "withdrawn", "!way back"], close=[0], lines=[
  "The hub does it for them.",
  "It programs N C C dynamic routes into every attached V P C spoke.",
  "The hub route table is read-only and fully managed. You don't edit it, you watch it.",
  "It updates when B G P routes are advertised or withdrawn, and when spokes or subnets come and go.",
  "So on-prem prefixes reach every V P C. What about the way back?",
 ]),
 dict(id="back1", visual="cloudhub", params={**G, "flows": flows((R_OUT, "blue", 1), (DATA_C, "teal", 3)),
      "hl": {"vA": 0, "hy": 2, "cr": 2}, "tags": [["STEP 3: ADVERTISE BACK", "blue"]]},
      badge="STEP 3: ADVERTISE BACK", bullets=[(2, "Include import ranges"), (2, "Or custom advertisements")],
      q=[[4, 640, 470]], kw=["way back", "advertise them", "all IPv4 ranges", "both directions", "!which path wins"], close=[0], lines=[
  "The way back is the step people forget.",
  "V P C spokes export their subnets to the hub, but on-prem only learns them if you advertise them.",
  "Set the hybrid spoke's include import ranges to all I P v four ranges, or add custom Cloud Router advertisements.",
  "Now traffic flows in both directions.",
  "But with two Interconnect locations, which path wins?",
 ]),
 dict(id="path1", visual="routes", params={"left": "ON-PREM", "right": "VPC SPOKE", "hud": "MED BECOMES ROUTE PRIORITY · INTER-REGION COST ADDED",
      "lr": ["MED 10 → priority 10", "MED 20 → priority 20", "Other region: 275"], "rl": ["Tune MED on-prem"], "lrAt": 1, "rlAt": 4},
      badge="WHICH PATH WINS?", bullets=[(1, "MED → priority"), (2, "Regional or global mode"), (4, "Change MED on-prem")],
      q=[[5, 640, 470]], kw=["MED", "inter-region cost", "global", "doesn't matter", "on-prem", "!what changed"], close=[0], lines=[
  "Your on-prem MED decides.",
  "Cloud Router turns MED values into route priorities, and adds an inter-region cost for routes from other regions. In Google's example: ten, twenty, and two seventy five.",
  "The routing V P C's dynamic routing mode sets the reach: regional programs routes only in the hybrid spoke's region, global in all regions.",
  "The workload V P C's own routing mode doesn't matter. It has no Cloud Router.",
  "So to steer traffic, you change MED on-prem. And hybrid spokes support only legacy best path selection.",
  "That's the design as it was. So what changed on December tenth?",
 ]),
 dict(id="new1", visual="cloudhub", params={**G, "zones": ZONES[:1] + [{**ZONES[1], "label": "OTHER PROJECT"}] + ZONES[2:],
      "flows": flows((R_IN, "gold", 1), (["hy", [-0.2, -1.95], [3.0, -1.95], "vC"], "teal", 3)), "hl": {"hy": 1, "hub": 2}, "tags": [["DEC 10, 2026 · PREVIEW", "teal"]]},
      badge="NEW ON DEC 10", bullets=[(1, "Hybrid spokes: other project"), (3, "PSC: routing VPC = spoke")],
      q=[[4, 640, 470]], kw=["project boundary", "different project", "multiple routing VPC", "also be a VPC spoke", "!silently"], close=[0], lines=[
  "A project boundary moved.",
  "Until now, hybrid spokes had to sit in the hub's project. Since December tenth, they can live in a different project, in Preview.",
  "The same release notes clarify that one hub supports multiple routing V P C networks.",
  "One catch: for propagated Private Service Connect connections to reach on-prem, the routing V P C must also be a V P C spoke.",
  "And there's one mistake that makes packets silently drop. What is it?",
 ]),
 dict(id="drop1", visual="cloudhub", params={**G, "flows": flows((["dc", "hy"], "coral", 0)), "down": {"hy": 1}, "downLabel": "NOT A SPOKE",
      "hl": {"dc": 0}, "tags": [["TRAFFIC DROPPED", "coral"]]},
      badge="THE SILENT DROP", warn=True, bullets=[(1, "Not a hybrid spoke here"), (2, "Hub routes unusable")],
      q=[[3, 640, 470]], kw=["isn't a spoke", "same hub", "dropped", "!other limits"], close=[0], lines=[
  "A tunnel that isn't a spoke.",
  "If traffic enters through a VLAN attachment or V P N tunnel that isn't a hybrid spoke on the same hub, it can't use the hub's routes.",
  "Google's docs say those packets are dropped.",
  "So which other limits should you check before you build?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["Mesh/star: permanent", "No subnet overlap", "Exchange: IPv4 only", "CIDR rules, not tags"], "top": 2.55, "gap": 1.08, "cz": 9.6},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]],
      kw=["Four", "irreversible", "overlapping", "IPv4", "CIDR", "!pattern"], close=[0], lines=[
  "Four, from Google's own documents.",
  "One: choosing full mesh or star topology for the hub is irreversible. Decide before the first spoke.",
  "Two: spokes cannot have overlapping subnets.",
  "Three: route exchange between hybrid and V P C spokes is I P v four only.",
  "Four: a full mesh doesn't restrict traffic. Use Cloud N G F W with CIDR-based rules, because tags don't work over N C C connected networks.",
  "Now look back at the path. Did you spot the pattern?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Learn via BGP", "Hub distributes", "Advertise back", "Steer with MED"]},
      badge="THE WHOLE PATH", bullets=[], kw=["one loop", "Learn", "Distribute", "Advertise", "Steer"], close=[0], lines=[
  "It's one loop, four steps.",
  "Learn: Cloud Routers in the routing V P C hear on-prem over B G P.",
  "Distribute: the hub programs those routes into every V P C spoke.",
  "Advertise back: include import ranges, or custom advertisements.",
  "Steer: MED on-prem, because the workload V P Cs have no say.",
 ]),
 dict(id="end1", visual="cloudhub", params={**G, "flows": flows((R_IN, "gold", 0), (R_A, "gold", 0), (R_B, "gold", 0), (R_C, "gold", 0), (DATA_B, "teal", 0), (R_OUT, "blue", 0)),
      "hl": {"hub": 0}, "tags": [["PEERINGS BETWEEN SPOKES: 0", "coral"]]},
      badge="THE TAKEAWAY", bullets=[(1, "Learn, distribute, return")], kw=["peering mesh", "one routing VPC", "comments"], close=[1], lines=[
  "So, how does on-prem reach every V P C without a peering mesh?",
  "One routing V P C learns the routes, one hub hands them to every spoke, and you advertise the subnets back.",
  "Would you keep your routing V P C in the hub's project, or split it out with the new Preview? Tell me in the comments.",
 ]),
]

BLOG = {"title": "ON-PREM TO EVERY VPC", "subtitle": "Google Cloud NCC dynamic route exchange",
        "before": "LEARN: on-prem routes via BGP into the hub", "after": "RETURN: advertise spoke subnets back",
        "before_scene": "in1", "after_scene": "back1",
        "credit": "Based on: Cross-Cloud Network inter-VPC connectivity using NCC, Google Cloud"}

CREDIT = "Based on: Cross-Cloud Network inter-VPC connectivity using Network Connectivity Center, Google Cloud Architecture Center"
CREDIT_SCENES = ["hook1", "parts1", "in1", "prog1", "back1", "new1", "drop1", "end1"]

HOOK = {"tag": "GOOGLE CLOUD NCC", "line1": "ON-PREM TO EVERY VPC", "line2": "WITHOUT A PEERING MESH", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
