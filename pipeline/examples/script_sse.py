# "Stop hairpinning users through the SSE cloud": Amazon VPC SSE connect (GA Nov 29, 2026). ~5 min.
# Sources: AWS What's New "Amazon VPC SSE connect helps secure network access" (Nov 29, 2026); AWS Network Manager docs:
# "What is Amazon VPC SSE connect?", "How Amazon VPC SSE connect works", "Get started with Amazon VPC SSE connect",
# "Security in Amazon VPC SSE connect"; Transit Gateway guide "SSE connect attachments"; Amazon VPC SSE connect product page.
# Layout for the "sse" visual: x -6..6, y -2.4..3.0

OLD_ZONES = [{"x": 1.2, "y": 2.45, "w": 5.4, "h": 1.0, "color": "coral", "label": "SSE PROVIDER CLOUD"},
             {"x": 2.6, "y": -0.7, "w": 7.4, "h": 3.4, "color": "teal", "label": "YOUR AWS NETWORK"}]
OLD_NODES = [
 {"id": "ru", "label": "REMOTE USERS", "kind": "user", "x": -4.7, "y": 2.45},
 {"id": "br", "label": "BRANCH", "kind": "branch", "x": -4.7, "y": -0.6},
 {"id": "sse", "label": "SSE CLOUD", "kind": "sse", "x": 0.9, "y": 2.45},
 {"id": "tgw", "label": "TRANSIT GW", "kind": "tgw", "x": 0.3, "y": -0.6},
 {"id": "v1", "label": "APP VPC A", "kind": "vpc", "x": 3.0, "y": 0.2},
 {"id": "v2", "label": "APP VPC B", "kind": "vpc", "x": 3.0, "y": -1.7},
 {"id": "c1", "label": "CONNECTOR", "kind": "conn", "x": 5.2, "y": 0.2},
 {"id": "c2", "label": "CONNECTOR", "kind": "conn", "x": 5.2, "y": -1.7},
]
OLD_LINKS = [["ru", "sse", "tunnel"], ["br", "sse", "tunnel"], ["sse", "c1", "tunnel"], ["sse", "c2", "tunnel"],
             ["c1", "v1"], ["c2", "v2"], ["br", "tgw"], ["tgw", "v1"], ["tgw", "v2"]]

NEW_ZONES = [{"x": -0.2, "y": 2.55, "w": 3.6, "h": 1.0, "color": "blue", "label": "SSE PROVIDER"},
             {"x": 1.1, "y": -0.6, "w": 7.8, "h": 3.6, "color": "teal", "label": "YOUR AWS NETWORK"}]
NEW_NODES = [
 {"id": "ru", "label": "REMOTE USERS", "kind": "user", "x": -4.7, "y": 2.55},
 {"id": "br", "label": "BRANCH", "kind": "branch", "x": -4.7, "y": -1.0},
 {"id": "sse", "label": "SSE PROVIDER", "kind": "sse", "x": 0.0, "y": 2.55},
 {"id": "saas", "label": "SAAS / WEB", "kind": "app", "x": 2.6, "y": 2.55},
 {"id": "sc", "label": "SSE CONNECT", "kind": "ssec", "x": 0.0, "y": 0.6},
 {"id": "tgw", "label": "TGW / CLOUD WAN", "kind": "tgw", "x": 0.0, "y": -1.0},
 {"id": "v1", "label": "APP VPC A", "kind": "vpc", "x": 3.4, "y": 0.1},
 {"id": "v2", "label": "APP VPC B", "kind": "vpc", "x": 3.4, "y": -1.8},
]
NEW_LINKS = [["ru", "sse", "tunnel"], ["sse", "saas"], ["sse", "sc", "tunnel"], ["sc", "tgw"], ["br", "tgw"], ["tgw", "v1"], ["tgw", "v2"]]

OLD_TAGS = [["BEFORE: CONNECTOR PER VPC", "coral"]]
NEW_TAGS = [["SSE CONNECT · GA NOV 2026", "gold"]]

SCENES = [
 dict(id="hook1", visual="sse", params={"zones": OLD_ZONES, "nodes": OLD_NODES, "links": OLD_LINKS,
      "flows": [{"path": ["br", "tgw", "v1"], "color": "blue", "at": 0}, {"path": ["ru", "sse", "c1", "v1"], "color": "coral", "at": 0}],
      "hl": {"c1": 0, "c2": 0, "sse": 0}}, badge=None, bullets=[], lines=[
  "Your user traffic detours through the S S E cloud and back.",
  "And every V P C runs its own connector, just so users can reach it.",
  "In late November, A W S shipped a way to plug the provider straight into your transit gateway or Cloud WAN.",
  "Here's how the traffic flows, and four checks to make before you attach it.",
 ]),
 dict(id="old1", visual="sse", params={"zones": OLD_ZONES, "nodes": OLD_NODES, "links": OLD_LINKS,
      "flows": [{"path": ["br", "sse", "c2", "v2"], "color": "coral", "at": 2}], "hl": {"c1": 1, "c2": 1}}, badge="THE USUAL PATTERN", warn=True,
      bullets=[(1, "Connector in each VPC"), (2, "Users go via the SSE cloud")], lines=[
  "First, the pattern most teams run today.",
  "Remote users connect to the provider's cloud, which reaches your private apps through connectors you deploy in each V P C.",
  "Branch traffic for those apps can take the same route: out to the provider's cloud, and back in again.",
  "Yet many of those branches already reach A W S directly. Two access networks, same applications.",
 ]),
 dict(id="old2", visual="checklist", params={"items": ["Connector in every VPC", "Traffic out and back in", "Two access networks", "Two teams, two consoles"]},
      badge="THE HIDDEN COST", warn=True, bullets=[], lines=[
  "That costs you in four places.",
  "Connector appliances to deploy, patch and scale in every V P C.",
  "A detour through the provider's cloud.",
  "A second access network beside the one your branches use.",
  "And two teams who each see only half of the path.",
 ]),
 dict(id="new1", visual="sse", params={"zones": NEW_ZONES, "nodes": NEW_NODES, "links": NEW_LINKS,
      "flows": [{"path": ["sse", "sc", "tgw"], "color": "gold", "at": 0, "tunnel": True}], "hl": {"sc": 0, "tgw": 1}},
      badge="SSE CONNECT", bullets=[(0, "Global resource"), (1, "TGW or Cloud WAN"), (2, "Cisco, Netskope, Versa: GA")], lines=[
  "S S E connect is a global resource in A W S Network Manager. It peers with one provider, in the regions you pick.",
  "It joins your network through an attachment: regional on a transit gateway, one global attachment on Cloud WAN.",
  "Cisco, Netskope and Versa Networks are generally available, with Fortinet and Palo Alto Networks in preview.",
 ]),
 dict(id="roles1", visual="loop", params={"items": ["AWS", "SSE VENDOR", "YOU"]}, badge="WHO DOES WHAT", bullets=[(2, "AWS: connectivity only"), (3, "Provider: auth, policy, SNAT"), (4, "You: routing")], lines=[
  "Be clear on who owns what. The A W S docs are blunt about it.",
  "Three roles.",
  "A W S provides connectivity only. It does not authenticate users, inspect traffic or apply policy.",
  "Your S S E provider authenticates users, applies policy, inspects traffic, and performs source NAT.",
  "And you choose which traffic goes to the provider, and you configure the routing.",
  "So the routing design is yours.",
 ]),
 dict(id="rt1", visual="routes", params={"left": "SSE CONNECT", "right": "NETWORK", "hud": "WHAT SSE CONNECT ADVERTISES AND LEARNS",
      "lr": ["0.0.0.0/0", "::/0", "Provider SNAT ranges"], "rl": ["Your VPC prefixes", "Branch + DC prefixes"], "lrAt": 1, "rlAt": 3},
      badge="ROUTING", bullets=[(1, "Default routes + SNAT ranges"), (3, "Your prefixes, re-originated")], lines=[
  "Here's the routing.",
  "S S E connect advertises default routes for I P v four and I P v six, plus your provider's source NAT ranges.",
  "On a transit gateway, you enable propagation only into the route tables that should use the provider.",
  "In the other direction, it re-originates your prefixes toward the provider, so allowed traffic finds its way back.",
  "You can view all of it with Get S S E Connect Routes. Those routes are read-only.",
 ]),
 dict(id="flow1", visual="sse", params={"zones": NEW_ZONES, "nodes": NEW_NODES, "links": NEW_LINKS,
      "flows": [{"path": ["ru", "sse", "sc", "tgw", "v1"], "color": "teal", "at": 1}], "hl": {"sse": 1, "sc": 2, "v1": 3}},
      badge="REMOTE USER → PRIVATE APP", bullets=[(1, "Provider: auth + SNAT"), (2, "Attachment by prefix"), (3, "Return via SNAT route")], lines=[
  "Now follow a remote user to a private application.",
  "The provider authenticates the user, applies policy, performs source NAT, and hands allowed traffic to S S E connect.",
  "S S E connect picks the attachment that can reach the application's prefix, and the app can stay in a private subnet.",
  "Return traffic follows the route to the provider's source NAT address.",
  "Traffic can even enter in one region and reach your network in another.",
 ]),
 dict(id="flow2", visual="sse", params={"zones": NEW_ZONES, "nodes": NEW_NODES, "links": NEW_LINKS,
      "flows": [{"path": ["br", "tgw", "sc", "sse", "saas"], "color": "gold", "at": 1}], "hl": {"br": 1, "sse": 3}},
      badge="BRANCH → SAAS", bullets=[(1, "DX / VPN / SD-WAN"), (2, "Default route → SSE"), (4, "Cloud WAN: send-to")], lines=[
  "Next, a branch user opening a SaaS app.",
  "Traffic enters A W S over Direct Connect, Site-to-Site V P N, or S D-WAN.",
  "The default route sends it through the S S E connect attachment.",
  "The provider inspects it, performs source NAT, and sends allowed traffic to its destination.",
  "On Cloud WAN, you place the attachment in a network function group, and use send-to for the segments that need it.",
 ]),
 dict(id="flow3", visual="sse", params={"zones": NEW_ZONES, "nodes": NEW_NODES, "links": NEW_LINKS,
      "flows": [{"path": ["v1", "tgw", "v2"], "color": "blue", "at": 2}, {"path": ["v2", "tgw", "sc", "sse", "saas"], "color": "gold", "at": 1}], "hl": {"tgw": 2}},
      badge="EAST-WEST STAYS DIRECT", bullets=[(1, "VPC → SaaS via SSE"), (2, "More-specific routes win")], lines=[
  "The third pattern is still in preview: your workloads going out to the internet.",
  "A default route sends V P C traffic through the attachment to the provider for inspection.",
  "But more-specific routes keep east-west traffic on its direct path, so V P C to V P C never takes the detour.",
  "So your route tables decide what gets inspected.",
 ]),
 dict(id="plan1", visual="checklist", params={"items": ["Allow SNAT ranges", "No overlapping prefixes", "TGW: 3 features off", "At least 2 Regions"]},
      badge="BEFORE YOU ATTACH IT", bullets=[], lines=[
  "Here are the four checks that catch teams out.",
  "One: security groups, network ACLs and app allowlists must allow the provider's source NAT ranges.",
  "Two: prefixes advertised through different attachments on the same S S E connect must not overlap.",
  "Three: the transit gateway needs encryption support, one to one NAT and policy-based routing turned off.",
  "Four: you pick at least two regions where S S E connect peers with the provider.",
  "And check what is still in preview before you promise a design.",
 ]),
 dict(id="end1", visual="sse", params={"zones": NEW_ZONES, "nodes": NEW_NODES, "links": NEW_LINKS,
      "flows": [{"path": ["ru", "sse", "sc", "tgw", "v1"], "color": "teal", "at": 0}, {"path": ["br", "tgw", "sc", "sse", "saas"], "color": "gold", "at": 0},
                {"path": ["v1", "tgw", "v2"], "color": "blue", "at": 0}]}, badge="THE TAKEAWAY", bullets=[(0, "Two owners, one path")], lines=[
  "The big shift is simple.",
  "Your S S E provider stops being a separate cloud you tunnel to, and becomes one more attachment on your network.",
  "Policy stays with the provider. Routing stays with you.",
  "Would you move your remote access onto your transit gateway, or keep it separate? Tell me in the comments.",
 ]),
]

# Blog image: two caption-free frames (scene ids below, taken 0.7 s before each scene ends) under a headline.
BLOG = {"title": "SSE INSIDE YOUR AWS NETWORK", "subtitle": "Amazon VPC SSE connect, GA Nov 2026",
        "before": "BEFORE: connector in every VPC", "after": "SSE CONNECT: one attachment on TGW / Cloud WAN",
        "before_scene": "old1", "after_scene": "flow2",
        "credit": "Based on: How Amazon VPC SSE connect works, AWS docs"}

CREDIT = "Based on: How Amazon VPC SSE connect works, AWS documentation"
CREDIT_SCENES = ["new1", "flow1", "flow2", "flow3", "end1"]

HOOK = {"tag": "AWS · SSE CONNECT", "line1": "STOP HAIRPINNING USERS", "line2": "THROUGH THE SSE CLOUD", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
