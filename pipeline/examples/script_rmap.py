# "One prefix too many, and ExpressRoute drops BGP": Azure Route Server route maps (GA, Microsoft Learn updated Nov 3, 2026)
# as an Azure hub-and-spoke design scenario: summarize outbound, drop inbound, prepend to steer. ~5 min.
# Sources: Microsoft Learn "About route maps for Azure Route Server" (route-maps-about, GA, updated 2026-11-03);
#   "Configure route maps for Azure Route Server" (route-maps-how-to, 2026-11-03); scenarios "Apply route maps to an NVA in a spoke
#   virtual network", "Drop inbound routes by using route maps" (2026-11-03), "Prepend routes by using route maps";
#   "What is Azure Route Server?" (overview: limits table, 1,000-route note); Azure Networking Blog "Route summarization in Azure
#   Route Server" (Fabrizio Ferri, Microsoft, Nov 4, 2026: 50 spokes, 100 /24s -> 3 aggregates; >1,000 prefixes -> ER BGP disconnected).
# Open-loop structure (house style since 2026-12-10). New builder: rmap (route-map rule panel).
# Layout for the "cloudhub" visual (cx 0): x -6..6, y -2.4..3.0

ZONES = [{"x": -4.8, "y": -0.2, "w": 2.6, "h": 3.7, "color": "blue", "label": "ON-PREM"},
         {"x": -0.6, "y": -0.2, "w": 4.6, "h": 3.7, "color": "teal", "label": "HUB VNET"},
         {"x": 4.55, "y": -0.2, "w": 2.7, "h": 3.7, "color": "coral", "label": "50 SPOKE VNETS"}]
NODES = [
 {"id": "dc", "label": "ON-PREM DC", "kind": "onprem", "x": -4.8, "y": 0.9},
 {"id": "br", "label": "BRANCHES", "kind": "onprem", "x": -4.8, "y": -1.3},
 {"id": "ergw", "label": "ER GATEWAY", "kind": "tgw", "x": -0.6, "y": 1.15},
 {"id": "rs", "label": "ROUTE SERVER", "kind": "ctrl", "x": -0.6, "y": -0.2},
 {"id": "nva", "label": "SD-WAN NVA", "kind": "fw", "x": -0.6, "y": -1.5},
 {"id": "s1", "label": "SPOKE 1", "kind": "vnet", "x": 4.55, "y": 1.1},
 {"id": "s2", "label": "SPOKE 2", "kind": "vnet", "x": 4.55, "y": -0.1},
 {"id": "s50", "label": "SPOKE 50", "kind": "vnet", "x": 4.55, "y": -1.3},
]
LINKS = [["dc", "ergw"], ["br", "nva", "tunnel"], ["ergw", "rs", "ctrl"], ["nva", "rs", "ctrl"],
         ["s1", "ergw"], ["s2", "ergw"], ["s50", "ergw"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}


def flows(*specs):
    return [{"path": p, "color": c, "at": a} for p, c, a in specs]


EG, DCT = [-0.6, 1.62], [-4.8, 1.37]
ADV = [["s1", EG, DCT], ["s2", [1.6, 1.0], EG, DCT], ["s50", [1.8, 0.5], EG, DCT]]
TAG0 = [["ROUTES TO AN ER CIRCUIT: MAX 1,000", "coral"]]

SCENES = [
 dict(id="hook1", visual="cloudhub", params={**G, "flows": flows(*[(p, "gold", 0) for p in ADV]), "hl": {"ergw": 0, "dc": 0}, "tags": TAG0},
      badge=None, bullets=[], q=[[2, 640, 470]], mech=[1, "OUTBOUND ROUTE MAP", 2.5],
      kw=["!drops your BGP session", "outbound route map", "!Who's even running BGP", "Route Server"], lines=[
  "Advertise one prefix too many, and ExpressRoute drops your B G P session.",
  "The fix has a name: an outbound route map.",
  "Wait, a route map? In Azure? Who's even running B G P here?",
  "Azure Route Server, now with generally available route maps. But where does the limit bite?",
 ]),
 dict(id="limit1", visual="cloudhub", params={**G, "flows": flows(([EG, DCT], "coral", 1)), "hl": {"ergw": 1, "dc": 2}, "down": {"dc": 2}, "downLabel": "BGP DISCONNECTED", "tags": TAG0},
      badge="THE LIMIT", warn=True, bullets=[(1, "> 1,000 prefixes to the circuit"), (2, "ER BGP session disconnected")],
      q=[[3, 640, 470]], kw=["circuit", "1,000 prefixes", "!disconnected", "!near that"], close=[0], lines=[
  "At the ExpressRoute circuit.",
  "Microsoft's Azure Networking Blog: if a V Net advertises more than one thousand prefixes to an ExpressRoute circuit, the limit is exceeded.",
  "And the B G P session between the ExpressRoute gateway and the circuit is disconnected.",
  "So how does a hub-and-spoke design ever get near that?",
 ]),
 dict(id="spokes1", visual="cloudhub", params={**G, "flows": flows((ADV[0], "gold", 1), (ADV[1], "gold", 1), (ADV[2], "gold", 1)), "hl": {"s1": 1, "s2": 1, "s50": 1, "ergw": 2},
      "tags": [["50 SPOKES x 2 /24s = 100 ROUTES", "gold"]]},
      badge="THE BLOG'S LAB", bullets=[(1, "50 spokes, 2 x /24 each"), (2, "100 routes from spokes")],
      q=[[3, 640, 470]], kw=["spokes multiply", "50 spoke VNets", "100 routes", "!who decides"], close=[0], lines=[
  "Faster than you think, because spokes multiply.",
  "In the blog's lab, fifty spoke V Nets peer with one hub, and each spoke uses two slash twenty-fours.",
  "That's one hundred routes headed for the circuit from the spokes alone.",
  "So who decides what actually leaves the hub?",
 ]),
 dict(id="rs1", visual="cloudhub", params={**G, "flows": flows((["br", "nva", "rs"], "gold", 2), (["rs", [1.6, -0.2], "s2"], "teal", 2), (["rs", "ergw"], "gold", 3)),
      "hl": {"rs": 1, "nva": 2}, "tags": [["ROUTE SERVER: CONTROL PLANE ONLY", "gold"]]},
      badge="ROUTE SERVER", bullets=[(1, "Managed BGP to NVAs"), (2, "Programs routes into the VNet")],
      q=[[3, 640, 470]], kw=["Route Server", "fully managed", "SD-WAN", "!plug in"], close=[0], lines=[
  "Route Server does.",
  "It's a fully managed service that exchanges routes over B G P between your N V As and Azure's software-defined network.",
  "It programs what S D-WAN appliances advertise into the V Net, and advertises V Net prefixes back.",
  "So where can a route map plug in?",
 ]),
 dict(id="where1", visual="cloudhub", params={**G, "flows": flows((["nva", "rs"], "gold", 1), (["ergw", "rs"], "gold", 1), (["s2", [1.6, -0.2], "rs"], "gold", 2)),
      "hl": {"nva": 1, "ergw": 1, "s2": 2, "rs": 3}, "tags": [["ONE MAP IN + ONE MAP OUT PER CONNECTION", "teal"]]},
      badge="FOUR ATTACH POINTS", bullets=[(1, "NVA peering, ER + VPN gateway"), (2, "Spoke VNet connection")],
      q=[[3, 640, 470]], kw=["four places", "same VNet", "peered spoke", "!best-path selection"], close=[0], lines=[
  "At four places.",
  "The B G P peering with an N V A, and the ExpressRoute and V P N gateway connections, all in the same V Net.",
  "Plus a connection to a peered spoke that runs its own N V A.",
  "Catch: outbound maps don't change best-path selection. So what's inside a map?",
 ]),
 dict(id="rule1", visual="rmap", params={"title": "ROUTE MAP RULE", "dir": "EVALUATED IN ORDER",
      "rule": {"name": "rule 1", "match": ["RoutePrefix  Contains", "10.1.0.0/16"], "action": ["Modify  |  Drop"], "next": "Continue  |  Terminate"},
      "inp": [["10.1.0.0/16", "the prefix itself"], ["10.1.5.0/24", "more specific"], ["10.2.0.0/16", "outside the match"]],
      "out": [["10.1.0.0/16", "matched", "gold"], ["10.1.5.0/24", "matched by Contains", "gold"], ["10.2.0.0/16", "no match: allowed", "teal"]],
      "at": {"inp": 0, "rule": 1, "out": 2}},
      badge="INSIDE A RULE", bullets=[], q=[[4, 640, 560]], kw=["in order", "community", "Contains", "drop or modify", "!allow, not deny"], close=[0], lines=[
  "Rules, evaluated in order.",
  "Match on a route prefix, a B G P community, or an A S path, with equals or contains.",
  "Equals is that exact prefix; contains adds everything more specific.",
  "The action is drop or modify, and the next step says continue or terminate.",
  "And if no rule matches? The default is allow, not deny. So how does any of this save the circuit?",
 ]),
 dict(id="sum1", visual="rmap", params={"title": "ROUTE MAP", "dir": "OUTBOUND TO ER CONNECTION",
      "rule": {"name": "summarization1", "match": ["spoke /24s in each range"], "action": ["Modify  RoutePrefix", "Replace with aggregate"], "next": "one rule per aggregate"},
      "inp": [["10.90.0.0/24", "spoke 1"], ["10.90.1.0/24", "spoke 1"], ["... 96 more", "spokes 2 to 49"], ["10.90.99.0/24", "spoke 50"]],
      "out": [["10.90.0.0/18", "aggregate 1", "gold"], ["10.90.64.0/19", "aggregate 2", "gold"], ["10.90.96.0/22", "aggregate 3", "gold"]],
      "at": {"inp": 0, "rule": 1, "out": 1}},
      badge="FIX 1: SUMMARIZE OUT", bullets=[], q=[[4, 640, 560]], kw=["three", "one rule per aggregate", "outbound", "three aggregates", "!What do they lose"], close=[0], lines=[
  "By turning a hundred routes into three.",
  "One rule per aggregate: a slash eighteen, a slash nineteen and a slash twenty-two, inside ten dot ninety.",
  "It's applied outbound, on the ExpressRoute connection.",
  "The connections dashboard should then show only the three aggregates.",
  "But summaries aren't free. What do they lose?",
 ]),
 dict(id="lose1", visual="rmap", params={"title": "ROUTE MAP", "dir": "INBOUND FROM SPOKE NVA",
      "rule": {"name": "major-net", "match": ["RoutePrefix  Equals", "10.80.0.0/24,10.81.0.0/24"], "action": ["Modify  RoutePrefix", "Replace 10.80.0.0/15"], "next": "Continue"},
      "inp": [["10.80.0.0/24", "AS path 5000"], ["10.81.0.0/24", "AS path 5000"]],
      "out": [["10.80.0.0/15", "AS path: none", "coral"]],
      "at": {"inp": 0, "rule": 0, "out": 2}},
      badge="WHAT SUMMARIES LOSE", warn=True, bullets=[], q=[[4, 640, 560]], kw=["attributes", "!community and the AS path", "no AS path", "only summarize", "!coming in"], close=[0], lines=[
  "Their attributes.",
  "Summarization strips the B G P community and the A S path from summarized routes, inbound and outbound.",
  "In Microsoft's spoke N V A example, two slash twenty-fours with A S path five thousand become one slash fifteen with no A S path.",
  "And route maps only summarize; don't use them to create more specific routes.",
  "So what about routes coming in from your N V A?",
 ]),
 dict(id="drop1", visual="rmap", params={"title": "ROUTE MAP", "dir": "INBOUND FROM NVA PEERING",
      "rule": {"name": "drop rule", "match": ["RoutePrefix  Contains", "10.122.0.0/16"], "action": ["Drop"], "next": "Terminate"},
      "inp": [["10.122.1.0/24", "from the NVA", "drop"], ["10.122.2.0/24", "from the NVA", "drop"], ["10.122.3.0/24", "from the NVA", "drop"], ["10.100.0.0/16", "from the NVA"]],
      "out": [["10.100.0.0/16", "learned", "teal"]],
      "at": {"inp": 0, "rule": 1, "out": 3}},
      badge="FIX 2: DROP IN", bullets=[], q=[[4, 640, 560]], kw=["before they spread", "contains", "terminate", "!gone", "!still advertises"], close=[0], lines=[
  "Filter them before they spread.",
  "An N V A advertises four routes; the rule matches prefix contains ten dot one twenty-two slash sixteen.",
  "Action drop, next step terminate, applied inbound on the B G P peering.",
  "The three ten dot one twenty-two routes are gone. Ten dot one hundred slash sixteen is still learned.",
  "The N V A still advertises them; Route Server just stops accepting and propagating them. So how do you steer a path instead?",
 ]),
 dict(id="prep1", visual="rmap", params={"title": "ROUTE MAP", "dir": "OUTBOUND TO BGP PEER",
      "rule": {"name": "prepend", "match": ["RoutePrefix  Equals", "10.0.0.0/16"], "action": ["Modify  AsPath  Add", "64511"], "next": None},
      "inp": [["10.0.0.0/16", "AS path 65515"]],
      "out": [["10.0.0.0/16", "AS path 64511 65515", "gold"]],
      "at": {"inp": 0, "rule": 1, "out": 2}},
      badge="FIX 3: PREPEND", bullets=[], q=[[4, 640, 560]], kw=["longer", "64511", "prefer", "!private AS numbers", "!breaks quietly"], close=[0], lines=[
  "Make it look longer.",
  "Microsoft's prepend example adds A S sixty-four five eleven to ten dot zero dot zero dot zero slash sixteen, outbound.",
  "The A S path becomes sixty-four five eleven, sixty-five five fifteen, so downstream peers prefer another path.",
  "Over ExpressRoute, private A S numbers get stripped, so use public ones there.",
  "Which leaves the traps. What breaks quietly?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["30-min upgrade", "2-byte ASNs only", "No P2S on VPN GW", "Map before spoke"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]], kw=["four", "30 minutes", "2-byte", "point-to-site", "before", "!in common"], close=[0], lines=[
  "Four of them, straight from the docs.",
  "One: the first map triggers an upgrade of up to thirty minutes. Plan a window.",
  "Two: only two-byte A S numbers, and never remove Azure's own B G P communities.",
  "Three: a V P N gateway with point-to-site configured makes route map creation fail.",
  "Four: for a spoke N V A, create the map before the virtual network connection, or it fails.",
  "Now, did you notice what every fix had in common?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Count what leaves", "Summarize out", "Drop in", "Prepend to steer", "Verify at the peer"]},
      badge="THE WHOLE PATH", bullets=[], kw=["never packets", "Count", "Summarize outbound", "Drop inbound", "receiving peer"], close=[0], lines=[
  "Each one changes routing information, never packets.",
  "Count what leaves the hub.",
  "Summarize outbound to stay under the limit.",
  "Drop inbound what shouldn't spread, and prepend to steer.",
  "Then verify in the dashboard and at the receiving peer.",
 ]),
 dict(id="end1", visual="cloudhub", params={**G, "flows": flows((["s1", EG, DCT], "teal", 0), (["br", "nva", "rs"], "gold", 0)), "hl": {"rs": 0, "ergw": 1},
      "tags": [["100 SPOKE ROUTES OUT AS 3", "teal"]]},
      badge="THE TAKEAWAY", bullets=[(1, "Summarize before the limit")], kw=["one prefix too many", "outbound route map", "1,000 prefixes"], close=[1], lines=[
  "So, one prefix too many can drop your ExpressRoute session.",
  "An outbound route map on Route Server keeps the count down, without renumbering a single spoke.",
  "How close is your hub to one thousand prefixes? Tell me in the comments.",
 ]),
]

BLOG = {"title": "ONE PREFIX TOO MANY", "subtitle": "Azure Route Server route maps",
        "before": "100 spoke routes head for the circuit", "after": "Outbound route map: 100 routes leave as 3",
        "before_scene": "spokes1", "after_scene": "end1",
        "credit": "Based on: Route maps for Azure Route Server, Microsoft Learn"}

CREDIT = "Based on: About route maps for Azure Route Server (Microsoft Learn) and Route summarization in Azure Route Server (Azure Networking Blog)"
CREDIT_SCENES = ["hook1", "limit1", "spokes1", "rs1", "where1", "end1"]

HOOK = {"tag": "AZURE ROUTE SERVER", "line1": "ONE PREFIX TOO MANY", "line2": "EXPRESSROUTE BGP DROPS", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
