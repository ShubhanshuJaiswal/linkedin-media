# "Routing intent has no auto-rollback": Azure Virtual WAN routing intent, inspecting VNet, branch and inter-hub traffic. ~5 min.
# Sources: Microsoft Learn "How to configure Virtual WAN Hub routing intent and routing policies" (updated Aug 2026);
# Azure Architecture Center "Hub-spoke network topology using Azure Virtual WAN" (updated Aug 2026);
# Microsoft Learn "What's new in Azure Virtual WAN?" (forced tunnel GA entries); Azure blog "Azure Virtual WAN now supports
# full mesh secure hub connectivity" (Jun 2023).
# Layout for the "cloudhub" visual: x -6..6, y -2.4..3.0

ZONES = [{"x": -2.85, "y": -0.45, "w": 5.7, "h": 3.2, "color": "teal", "label": "HUB A · REGION 1"},
         {"x": 2.85, "y": -0.45, "w": 5.7, "h": 3.2, "color": "blue", "label": "HUB B · REGION 2"}]
NODES = [
 {"id": "br", "label": "BRANCH", "kind": "onprem", "x": -4.4, "y": 2.15},
 {"id": "inet", "label": "INTERNET", "kind": "inet", "x": 0.0, "y": 2.45},
 {"id": "hubA", "label": "HUB A", "kind": "hub", "x": -1.9, "y": 0.3},
 {"id": "fwA", "label": "FIREWALL A", "kind": "fw", "x": -4.4, "y": 0.3},
 {"id": "hubB", "label": "HUB B", "kind": "hub", "x": 1.9, "y": 0.3},
 {"id": "fwB", "label": "FIREWALL B", "kind": "fw", "x": 4.4, "y": 0.3},
 {"id": "vA1", "label": "VNET A1", "kind": "vnet", "x": -3.8, "y": -1.5},
 {"id": "vA2", "label": "VNET A2", "kind": "vnet", "x": -1.2, "y": -1.5},
 {"id": "vB1", "label": "VNET B1", "kind": "vnet", "x": 1.2, "y": -1.5},
 {"id": "vB2", "label": "VNET B2", "kind": "vnet", "x": 3.8, "y": -1.5},
]
LINKS = [["br", "hubA", "tunnel"], ["hubA", "fwA"], ["hubB", "fwB"], ["hubA", "hubB"], ["hubA", "inet"], ["hubB", "inet"],
         ["vA1", "hubA"], ["vA2", "hubA"], ["vB1", "hubB"], ["vB2", "hubB"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}

INTER = ["vA1", "hubA", "fwA", "hubA", "hubB", "fwB", "hubB", "vB1"]
INTRA = ["vA1", "hubA", "fwA", "hubA", "vA2"]
BRANCH = ["br", "hubA", "fwA", "hubA", "vA2"]

SCENES = [
 dict(id="hook1", visual="cloudhub", params={**G, "flows": [{"path": INTER, "color": "gold", "at": 0}, {"path": BRANCH, "color": "teal", "at": 0}],
      "hl": {"fwA": 0, "fwB": 0}}, badge=None, bullets=[], lines=[
  "Turn on routing intent, and your hub route table changes for good.",
  "Remove it later, and Azure will not put your old routing back.",
  "So here is what it inspects, what it rewrites, and four checks first.",
 ]),
 dict(id="need1", visual="cloudhub", params={**G, "flows": [{"path": ["vA1", "hubA", "hubB", "vB1"], "color": "coral", "at": 1}],
      "hl": {"hubA": 1, "hubB": 2}}, badge="THE REQUIREMENT", warn=True,
      bullets=[(1, "VNet, branch, inter-hub"), (3, "Routing intent: the only way")], lines=[
  "Start with the requirement most security teams hand you.",
  "Inspect everything: virtual network to virtual network, branch to virtual network, and traffic between hubs in different regions.",
  "In Virtual WAN, spokes reach each other through the hub, and hubs reach each other over the Microsoft global backbone.",
  "Microsoft's docs are clear: routing intent is the only Virtual WAN way to inspect inter-hub traffic in the hub.",
 ]),
 dict(id="pol1", visual="cloudhub", params={**G, "flows": [{"path": ["vA1", "hubA", "fwA", "hubA", "inet"], "color": "gold", "at": 1},
      {"path": INTRA, "color": "teal", "at": 2}], "hl": {"fwA": 3}}, badge="TWO POLICIES",
      bullets=[(0, "Max two per hub"), (1, "Internet: 0.0.0.0/0"), (2, "Private: incl. inter-hub")], lines=[
  "Each hub gets at most two routing policies, and each policy has a single next hop.",
  "The internet traffic policy sends internet-bound traffic from branches and virtual networks to that next hop, and advertises a default route to them.",
  "The private traffic policy sends branch and virtual network traffic, including inter-hub traffic, through the next hop.",
  "That next hop can be Azure Firewall, a supported firewall N V A in the hub, or a SaaS solution.",
 ]),
 dict(id="rt1", visual="routes", params={"left": "POLICIES", "right": "DEFAULT RT", "hud": "WHAT IT WRITES INTO THE HUB'S DEFAULT ROUTE TABLE",
      "lr": ["_policy_PrivateTraffic", "10/8 · 172.16/12 · 192.168/16", "_policy_PublicTraffic: 0/0"], "rl": ["Propagate → none RT"], "lrAt": 1, "rlAt": 3},
      badge="WHAT IT REWRITES", warn=True, bullets=[(1, "Static routes → firewall"), (3, "Propagation: none"), (4, "No auto-restore")], lines=[
  "Now, what it rewrites.",
  "It writes static routes into the hub's default route table: the three R F C nineteen eighteen supernets and the default route, pointing at your security solution.",
  "Existing routes that exactly match those prefixes are removed.",
  "With a private policy, connections stay associated with the default route table, but propagate only to the none route table.",
  "Microsoft calls these changes irreversible. Remove routing intent, and nothing restores your previous setup.",
  "So save your gateways, connections and route tables first.",
 ]),
 dict(id="pre1", visual="checklist", params={"items": ["No custom route tables", "No static route to a VNet", "Next hop: Succeeded"]},
      badge="PREREQUISITES", bullets=[], lines=[
  "There are three prerequisites.",
  "One: no custom route tables. Only the default and none route tables can exist.",
  "Two: no static routes in the default route table pointing at a virtual network connection. Use B G P, or static routes on the connection.",
  "Three: your firewall or N V A must show a provisioning state of succeeded before you configure routing intent.",
 ]),
 dict(id="flow1", visual="cloudhub", params={**G, "flows": [{"path": INTRA, "color": "teal", "at": 1}, {"path": BRANCH, "color": "gold", "at": 2}],
      "hl": {"fwA": 1}, "tags": [["PRIVATE POLICY · HUB A", "teal"]]}, badge="INSIDE ONE HUB",
      bullets=[(1, "VNet → firewall → VNet"), (2, "Branch → firewall → VNet"), (3, "No hub router charge")], lines=[
  "Now follow the packets.",
  "Inside one hub, virtual network to virtual network traffic passes through the hub's firewall before it reaches the other spoke.",
  "Branch traffic, from site-to-site V P N or ExpressRoute, takes the same path through the firewall.",
  "One detail: this traffic uses the Azure platform, not the hub router, so hub router data processing isn't charged.",
 ]),
 dict(id="flow2", visual="cloudhub", params={**G, "flows": [{"path": INTER, "color": "gold", "at": 1}],
      "hl": {"fwA": 1, "fwB": 1}, "tags": [["ROUTING INTENT ON EVERY HUB", "gold"]]}, badge="BETWEEN HUBS",
      bullets=[(1, "Inspected in both hubs"), (2, "Every hub, or asymmetry"), (3, "0/0 stays local")], lines=[
  "Between hubs, the rules get stricter.",
  "Microsoft's table for fully secured hubs shows hub-to-hub traffic inspected in both hubs.",
  "And inter-hub inspection needs routing intent enabled on all hubs, so traffic is routed symmetrically between those appliances.",
  "The default route is not carried across hubs either. Each hub's internet traffic leaves through its own local security solution.",
 ]),
 dict(id="egr1", visual="cloudhub", params={**G, "flows": [{"path": ["vB2", "hubB", "fwB", "hubB", "inet"], "color": "gold", "at": 1},
      {"path": ["vA1", "hubA", "fwA", "hubA", "br"], "color": "coral", "at": 2}], "hl": {"fwB": 1, "br": 2}}, badge="INTERNET EGRESS",
      bullets=[(1, "Direct access"), (2, "Forced tunnel"), (4, "Forced tunnel: no DNAT")], lines=[
  "For internet egress, you get two patterns.",
  "Direct access: the hub's security solution inspects traffic and sends it straight to the internet.",
  "Forced tunnel: the hub inspects first, then forwards via a default route learned from on-premises or an N V A.",
  "Forced tunnel is now generally available for Azure Firewall, firewall N V As and SaaS solutions.",
  "The trade-off, from the Azure Architecture Center: forced tunnel mode doesn't support D NAT, and can introduce asymmetric routing in some topologies.",
 ]),
 dict(id="chk1", visual="checklist", params={"items": ["VNet address-space cap", "Allowlist all FW IPs", "Private endpoints", "SD-WAN NVA: own hub"], "top": 2.55, "gap": 1.08, "cz": 9.6},
      badge="FOUR CHECKS", bullets=[], lines=[
  "Here are four checks that catch teams out.",
  "One: a hub supports at most six hundred connected virtual network address spaces, and routing intent changes may fail above ninety percent. Plan new hubs early.",
  "Two: Azure Firewall source NATs outbound flows across all its public I P addresses, so partner allowlists must include every one.",
  "Three: private endpoint traffic from on-premises can bypass the next hop. Enable route table network policies on those subnets.",
  "Four: an S D-WAN N V A and a separate firewall in one hub isn't supported yet. Use separate hubs, or put the S D-WAN N V A in a spoke.",
  "And check the support matrix for your cloud and region before you commit.",
 ]),
 dict(id="end1", visual="cloudhub", params={**G, "flows": [{"path": INTER, "color": "gold", "at": 0}, {"path": BRANCH, "color": "teal", "at": 0},
      {"path": ["vB2", "hubB", "fwB", "hubB", "inet"], "color": "blue", "at": 0}], "hl": {"fwA": 0, "fwB": 0}}, badge="THE TAKEAWAY",
      bullets=[(0, "Two policies per hub"), (1, "On every hub"), (2, "Save config first")], lines=[
  "Routing intent turns inspection into two declarative policies per hub.",
  "It has to be on every hub whose traffic you want inspected between regions.",
  "And it rewrites your hub routing, so export your current configuration first, and treat it as a one-way change.",
  "Would you inspect inter-hub traffic in both hubs, or keep inspection inside each region? Tell me in the comments.",
 ]),
]

BLOG = {"title": "VWAN ROUTING INTENT", "subtitle": "Inspect VNet, branch and inter-hub traffic in Azure",
        "before": "WITHOUT IT: no inter-hub inspection in the hub", "after": "ROUTING INTENT: private + internet policy, every hub",
        "before_scene": "need1", "after_scene": "flow2",
        "credit": "Based on: Hub-spoke topology using Azure Virtual WAN, Azure Architecture Center"}

CREDIT = "Based on: Hub-spoke network topology using Azure Virtual WAN, Azure Architecture Center (Microsoft)"
CREDIT_SCENES = ["hook1", "need1", "pol1", "flow1", "flow2", "egr1", "end1"]

HOOK = {"tag": "AZURE VIRTUAL WAN", "line1": "ROUTING INTENT HAS", "line2": "NO AUTO-ROLLBACK", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
