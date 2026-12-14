# "Link AWS and Azure privately with zero routers": AWS Interconnect - multicloud, as an AWS design scenario.
# Sources: AWS Interconnect User Guide ("What is AWS Interconnect?", "Getting started with multicloud");
# AWS Networking & Content Delivery blog "Build resilient and scalable multicloud connectivity architectures with
# AWS Interconnect - multicloud" (A. Huides, S. Riesco); AWS What's New Apr 14, 2026 (GA with Google Cloud), Jul 2026 (OCI GA),
# Aug 31, 2026 (Azure preview); IDC re:Invent 2026 recap (Dec 10, 2026: GA with Google Cloud, Azure, OCI); Azure GA Nov 17, 2026.
# Open-loop structure (house style since 2026-12-10): hook question -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the "mcloud" visual (cx 0): x -6..6, y -2.4..3.0

AWS = {"x": -2.65, "y": -0.3, "w": 7.2, "h": 3.6, "color": "blue", "label": "AWS"}
OTHER = {"x": 4.75, "y": -0.3, "w": 2.4, "h": 3.6, "color": "coral", "label": "OTHER CLOUD"}
IC = {"id": "ic", "label": "INTERCONNECT", "kind": "ic", "x": 2.15, "y": -0.35}
DX = {"id": "dx", "label": "DX GATEWAY", "kind": "dxgw", "x": -0.3, "y": -0.35}
CSP = {"id": "csp", "label": "CSP ROUTER", "kind": "csp", "x": 4.75, "y": 0.35}
RN = {"id": "rn", "label": "VNET / VPC", "kind": "vnet", "x": 4.75, "y": -1.2}
FAR = [IC, CSP, RN]
FAR_L = [["dx", "ic", "tunnel"], ["ic", "csp", "tunnel"], ["csp", "rn"]]

# Transit Gateway view (regional aggregation)
G_TGW = {"zones": [AWS, OTHER], "nodes": [
  {"id": "vA", "label": "VPC A", "kind": "vnet", "x": -5.1, "y": 0.85},
  {"id": "vB", "label": "VPC B", "kind": "vnet", "x": -5.1, "y": -0.35},
  {"id": "vC", "label": "VPC C", "kind": "vnet", "x": -5.1, "y": -1.55},
  {"id": "hub", "label": "TRANSIT GW", "kind": "tgw", "x": -2.75, "y": -0.35}, DX] + FAR,
  "links": [["vA", "hub"], ["vB", "hub"], ["vC", "hub"], ["hub", "dx"]] + FAR_L}
# Virtual private gateway view (one VPC)
G_VGW = {"zones": [AWS, OTHER], "nodes": [
  {"id": "vB", "label": "VPC", "kind": "vnet", "x": -5.1, "y": -0.35},
  {"id": "hub", "label": "VGW", "kind": "tgw", "x": -2.75, "y": -0.35}, DX] + FAR,
  "links": [["vB", "hub"], ["hub", "dx"]] + FAR_L}
# Cloud WAN view (two Regions, one global core network)
G_WAN = {"zones": [AWS, OTHER], "nodes": [
  {"id": "vA", "label": "VPC REGION 1", "kind": "vnet", "x": -5.1, "y": 0.75},
  {"id": "vC", "label": "VPC REGION 2", "kind": "vnet", "x": -5.1, "y": -1.45},
  {"id": "cA", "label": "CNE REGION 1", "kind": "cne", "x": -2.75, "y": 0.75},
  {"id": "cB", "label": "CNE REGION 2", "kind": "cne", "x": -2.75, "y": -1.45}, DX] + FAR,
  "links": [["vA", "cA"], ["vC", "cB"], ["cA", "cB", "ctrl"], ["cA", "dx"], ["cB", "dx"]] + FAR_L}
# Physical view: four connections across two facilities
G_PHYS = {"zones": [{"x": 0, "y": 1.2, "w": 2.6, "h": 1.9, "color": "teal", "label": "FACILITY A", "lx": -.2},
                    {"x": 0, "y": -0.8, "w": 2.6, "h": 1.9, "color": "gold", "label": "FACILITY B", "lx": -.2, "ly": -2.32}],
  "nodes": [{"id": "dx", "label": "AWS SIDE", "kind": "dxgw", "x": -4.2, "y": 0.2},
            {"id": "L1", "label": "LINK 1", "kind": "lnk", "x": 0, "y": 1.65}, {"id": "L2", "label": "LINK 2", "kind": "lnk", "x": 0, "y": 0.75},
            {"id": "L3", "label": "LINK 3", "kind": "lnk", "x": 0, "y": -0.35}, {"id": "L4", "label": "LINK 4", "kind": "lnk", "x": 0, "y": -1.25},
            {"id": "csp", "label": "CSP ROUTER", "kind": "csp", "x": 4.2, "y": 0.2}],
  "links": [["dx", "L1"], ["dx", "L2"], ["dx", "L3"], ["dx", "L4"], ["L1", "csp", "tunnel"], ["L2", "csp", "tunnel"], ["L3", "csp", "tunnel"], ["L4", "csp", "tunnel"]]}


def flows(*specs):
    return [{"path": p, "color": c, "at": a} for p, c, a in specs]


DATA = ["vB", "hub", "dx", "ic", "csp", "rn"]
R_OUT = ["vA", "hub", "dx", "ic", "csp"]
R_IN = ["rn", "csp", "ic", "dx", "hub", "vC"]
PHYS = lambda a: flows(*[(["dx", f"L{i}", "csp"], "teal", a) for i in range(1, 5)])

SCENES = [
 dict(id="hook1", visual="mcloud", params={**G_TGW, "flows": flows((DATA, "teal", 0), (R_IN, "blue", 0), (["vA", "hub", "dx", "ic"], "gold", 0)),
      "hl": {"ic": 0, "dx": 0}, "tags": [["ROUTERS YOU BUILD: 0", "teal"]]},
      badge=None, bullets=[], q=[[2, 790, 330]], mech=[1, "CREATE · KEY · ACCEPT", 2.5],
      kw=["zero routers", "create, key, accept", "!What's actually happening", "pass a key"], lines=[
  "How do you link A W S and Azure privately, with zero routers?",
  "A W S's answer is Interconnect multicloud: create, key, accept.",
  "Wait. Three steps replace cross-connects and B G P? What's actually happening?",
  "Two clouds build the link for you. You only pass a key between them.",
 ]),
 dict(id="old1", visual="loop", params={"items": ["ROUTERS", "X-CONNECTS", "BGP YOU RUN"]},
      badge="WHAT IT REMOVES", bullets=[], q=[[3, 640, 330]], kw=["removes", "no longer", "bandwidth", "!actually manage"], close=[0], lines=[
  "Start with what it removes.",
  "Per A W S, you no longer configure routers, order cross-connects, or manage B G P peering.",
  "You pick a region, a bandwidth, and a provider. Nothing else?",
  "So if there's no router to log into, what do you actually manage?",
 ]),
 dict(id="obj1", visual="mcloud", params={**G_TGW, "flows": flows((["dx", "ic", "csp"], "gold", 1)), "hl": {"ic": 1, "dx": 2, "csp": 3}},
      badge="ONE OBJECT", bullets=[(1, "Interconnect: 1 object"), (2, "AWS side: DX gateway")],
      q=[[5, 790, 330]], kw=["One object", "single logical object", "Direct Connect gateway", "router", "November", "!creates it first"], close=[0], lines=[
  "One object, called an interconnect.",
  "It shows up in your account as a single logical object. But it has two ends.",
  "On the A W S side, its attach point is always a Direct Connect gateway.",
  "On the other side, it's the other cloud's router.",
  "Google Cloud went G A in April, and Oracle in July. Azure followed in November.",
  "But one object across two clouds? Who creates it first?",
 ]),
 dict(id="key1", visual="mcloud", params={**G_TGW, "flows": flows((["dx", "ic"], "gold", 3), (["csp", "ic"], "gold", 4), (DATA, "teal", 4)),
      "hl": {"dx": 2, "ic": 3, "csp": 4}, "tags": [["CREATE · KEY · ACCEPT", "gold"]]},
      badge="CREATE · KEY · ACCEPT", bullets=[(1, "Create: CSP, regions, speed"), (3, "Key: to the other cloud")],
      q=[[5, 790, 330]], kw=["Either side", "create", "Direct Connect gateway", "activation key", "within minutes", "!really under it"], close=[0], lines=[
  "Either side can.",
  "In the A W S console, you create it: pick the other cloud, both regions, and a bandwidth.",
  "You name a Direct Connect gateway, and your account I D on the other cloud.",
  "A W S then shows an activation key. And that key is the whole trick.",
  "Accept with that key on the other cloud, and both sides provision automatically, typically within minutes.",
  "Minutes, for a private link between two clouds. So what's really under it?",
 ]),
 dict(id="phys1", visual="mcloud", params={**G_PHYS, "flows": PHYS(0), "down": {"L2": 3}, "downLabel": "MAINT", "hl": {"L1": 2, "L3": 2, "L4": 2}},
      badge="UNDER THE OBJECT", bullets=[(1, "2+ facilities"), (2, "4 links, ECMP"), (4, "MACsec by default")],
      q=[[5, 640, 560]], kw=["Four connections", "two physically separate facilities", "ECMP", "at least one link", "MACsec", "!reach it"], close=[0], lines=[
  "Four connections.",
  "Every interconnect spans redundant devices in at least two physically separate facilities.",
  "It uses a four-connection model with E C M P load balancing.",
  "So during planned maintenance, at least one link stays up.",
  "Links to the other cloud are encrypted with Mac sec by default, and carry traffic only while encryption is up.",
  "So the pipe is redundant and encrypted. But how do your V P Cs reach it?",
 ]),
 dict(id="vgw1", visual="mcloud", params={**G_VGW, "flows": flows((["vB", "hub", "dx", "ic", "csp", "rn"], "teal", 1)), "hl": {"hub": 1, "vB": 2}},
      badge="OPTION 1: VGW", bullets=[(1, "One VPC"), (2, "No transitive routing")],
      q=[[3, 640, 560]], kw=["three gateways", "virtual private gateway", "!its own", "!many VPCs"], close=[0], lines=[
  "Through one of three gateways.",
  "The simplest is a virtual private gateway on a single V P C.",
  "It fits one workload in one region. But every V P C needs its own, with no transitive routing.",
  "So what happens when you have many V P Cs?",
 ]),
 dict(id="tgw1", visual="mcloud", params={**G_TGW, "flows": flows((R_OUT, "gold", 2), (R_IN, "blue", 3), (DATA, "teal", 1)),
      "hl": {"hub": 0, "dx": 2, "ic": 4}, "tags": [["TGW: LOCAL INTERCONNECT ONLY", "coral"]]},
      badge="OPTION 2: TRANSIT GW", bullets=[(1, "Per-environment tables"), (2, "You set the prefixes")],
      q=[[5, 640, 560]], kw=["Transit Gateway", "inspection VPC", "you choose", "back", "!local to its own region", "!more than one region"], close=[0], lines=[
  "You aggregate them on a Transit Gateway, one per region.",
  "Route tables per environment keep them apart, and you can insert an inspection V P C.",
  "The Direct Connect gateway advertises your V P C prefixes over B G P, and on a Transit Gateway, you choose which ones.",
  "The other cloud advertises its subnets back the same way. But there's a catch.",
  "But a Transit Gateway can only reach an interconnect local to its own region.",
  "So what if your workloads live in more than one region?",
 ]),
 dict(id="cwan1", visual="mcloud", params={**G_WAN, "flows": flows((["vA", "cA", "dx", "ic", "csp", "rn"], "teal", 1), (["vC", "cB", "dx", "ic", "csp"], "gold", 2)),
      "hl": {"cA": 1, "cB": 2, "dx": 1}, "tags": [["ANY CNE → ANY INTERCONNECT", "teal"]]},
      badge="OPTION 3: CLOUD WAN", bullets=[(1, "Any CNE, any interconnect"), (3, "Segments + inspection")],
      q=[[4, 640, 560]], kw=["Cloud WAN", "any interconnect", "another", "network function group", "!every time"], close=[0], lines=[
  "That's where Cloud WAN comes in.",
  "Any Cloud WAN core network edge can reach any interconnect on the same Direct Connect gateway, globally.",
  "So a V P C in one region can use an interconnect placed in another.",
  "The design blog adds segments, with a network function group for inspection.",
  "So Cloud WAN wins every time, right?",
 ]),
 dict(id="trade1", visual="mcloud", params={**G_WAN, "flows": flows((["vC", "cB", "cA", "dx", "ic"], "coral", 1)), "hl": {"cB": 1, "cA": 2, "ic": 4}},
      badge="THE TRADE-OFFS", warn=True, bullets=[(1, "Cross-region latency"), (2, "Keep flows symmetric"), (3, "More links, more BGP")],
      q=[[4, 640, 560]], kw=["Not quite", "latency", "!symmetric", "cost", "!what do you check"], close=[0], lines=[
  "Not quite.",
  "Crossing regions to reach an interconnect can add latency. And it gets worse with inspection.",
  "Traffic through inspection has to stay symmetric, and that takes careful routing policy.",
  "Multiple interconnects, each with its own Direct Connect gateway, add cost and B G P complexity.",
  "So before you click create, what do you check?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["No overlapping IPs", "VGW/TGW: own region", "Free tier: 500 Mbps", "Watch utilization"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]], kw=["Four checks", "overlapping", "own region", "500 Mbps", "CloudWatch", "!in common"], close=[0], lines=[
  "Four checks, from A W S's own documents.",
  "One: overlapping I P ranges between the clouds cause routing conflicts.",
  "Two: virtual private gateways and Transit Gateways only reach an interconnect in their own region.",
  "Three: the free five hundred megabits tier can't be converted to a paid interconnect.",
  "Four: alarm on the Cloud Watch utilization metric before the link congests.",
  "Now look back. What did every step have in common?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Create: get a key", "Accept: other cloud", "Attach: DX gateway", "Hub: VGW/TGW/WAN"]},
      badge="THE WHOLE PATH", bullets=[], kw=["router", "Create", "Accept", "Attach", "hub"], close=[0], lines=[
  "None of them involved a router.",
  "Create the interconnect, and get a key.",
  "Accept it on the other cloud.",
  "Attach it to a Direct Connect gateway.",
  "Then pick the hub: one V P C, one region, or global.",
 ]),
 dict(id="end1", visual="mcloud", params={**G_TGW, "flows": flows((DATA, "teal", 0), (R_IN, "blue", 0), (R_OUT, "gold", 0)),
      "hl": {"ic": 0}, "tags": [["ROUTERS YOU BUILD: 0", "teal"]]},
      badge="THE TAKEAWAY", bullets=[(1, "Trade a key, not cables")], kw=["zero routers", "trade a key", "comments"], close=[1], lines=[
  "So, how do you link A W S and Azure privately, with zero routers?",
  "You trade a key, not cables. The design work moves to your gateway choice and your I P plan.",
  "Would you hang it off a Transit Gateway or Cloud WAN? Tell me in the comments.",
 ]),
]

BLOG = {"title": "AWS ↔ OTHER CLOUDS", "subtitle": "AWS Interconnect - multicloud, privately",
        "before": "REGIONAL: Transit Gateway, local interconnect", "after": "GLOBAL: Cloud WAN reaches any interconnect",
        "before_scene": "tgw1", "after_scene": "cwan1",
        "credit": "Based on: AWS Interconnect User Guide and AWS Networking blog, AWS"}

CREDIT = "Based on: AWS Interconnect User Guide; Build resilient and scalable multicloud connectivity architectures, AWS"
CREDIT_SCENES = ["hook1", "obj1", "key1", "phys1", "vgw1", "tgw1", "cwan1", "trade1", "end1"]

HOOK = {"tag": "AWS INTERCONNECT", "line1": "AWS TO AZURE, PRIVATE", "line2": "ZERO ROUTERS TO BUILD", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
