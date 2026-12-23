# "Firewall one subnet, not every VPC": AWS Transit Gateway policy-based routing (policy tables), walked as an AWS design scenario.
# Pegged to: GA in commercial Regions (What's New, Jul 30, 2026) and AWS GovCloud (US) (What's New, Dec 14, 2026).
# Sources: AWS What's New "AWS announces general availability of Policy-Based Routing on AWS Transit Gateway" (Jul 30 + Dec 14, 2026);
# AWS Networking & Content Delivery blog "Introducing policy-based routing for AWS Transit Gateway" (Nov 19, 2026; reference architecture);
# AWS Transit Gateway user guide: policy tables, concepts, limitations, example, quotas, flow logs (packets-lost-no-policy).
# Open-loop structure (house style since 2026-12-10).
# Layout for the "pbr" visual: node x within -4.4..4.2 (camera shifts right of the policy-table panel when ptable is set).

ZONES = [{"x": 3.0, "y": 0.1, "w": 2.9, "h": 3.4, "color": "blue", "label": "TO ON-PREM"}]
NODES = [
 {"id": "spA", "label": "SPOKE A", "kind": "vpc", "x": -3.3, "y": 1.2},
 {"id": "spB", "label": "SPOKE B", "kind": "vpc", "x": -3.3, "y": -1.2},
 {"id": "tgw", "label": "TRANSIT GW", "kind": "tgw", "x": 0.0, "y": 0.0},
 {"id": "insp", "label": "INSPECTION VPC", "kind": "fw", "x": 0.0, "y": 2.25},
 {"id": "dx", "label": "DIRECT CONNECT", "kind": "dxgw", "x": 3.0, "y": 0.9},
 {"id": "vpn", "label": "S2S VPN", "kind": "onprem", "x": 3.0, "y": -0.8},
]
LINKS = [["spA", "tgw"], ["spB", "tgw"], ["tgw", "insp"], ["tgw", "dx"], ["tgw", "vpn"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}

INSPECT = ["spA", "tgw", [-0.45, 1.15], "insp", [0.45, 1.15], "tgw", "spB"]
BACK = ["spB", "tgw", [0.45, 1.15], "insp", [-0.45, 1.15], "tgw", "spA"]
DIRECT = ["spA", [-1.2, 0.1], "tgw", [-1.2, -0.1], "spB"]
A_DX = ["spA", "tgw", "dx"]
B_VPN = ["spB", "tgw", "vpn"]
A_INSP_DX = ["spA", "tgw", [-0.45, 1.15], "insp", [0.45, 1.15], "tgw", "dx"]
B_INSP_VPN = ["spB", "tgw", [0.45, 1.15], "insp", [-0.45, 1.15], "tgw", "vpn"]


def flows(*specs):
    return [{"path": p, "color": c, "at": a} for p, c, a in specs]


# AWS user guide example (verbatim rule numbers / CIDR / route table names)
DOC_ROWS = [{"n": 100, "match": "src 10.1.10.0/24", "to": "tgw-rtb-firewall", "color": "gold", "at": 1},
            {"n": 200, "match": "any (catch-all)", "to": "tgw-rtb-default", "color": "teal", "at": 1}]
# AWS blog reference architecture: one policy table, five patterns (order shown, not AWS rule numbers)
REF_ROWS = [{"n": "1st", "match": "trusted host pair", "to": "direct", "color": "teal", "at": 1},
            {"n": "2nd", "match": "TCP 3306 + replies", "to": "direct", "color": "teal", "at": 2},
            {"n": "3rd", "match": "spoke <-> spoke", "to": "inspection", "color": "gold", "at": 3},
            {"n": "4th", "match": "A: DX · B: VPN", "to": "path selection", "color": "blue", "at": 4},
            {"n": "last", "match": "everything else", "to": "inspection", "color": "gold", "at": 5}]

SCENES = [
 dict(id="hook1", visual="pbr", params={**G, "flows": flows((INSPECT, "gold", 0), (A_DX, "teal", 0), (B_VPN, "blue", 0)),
      "hl": {"insp": 0, "tgw": 2}, "marks": [{"x": -3.3, "y": 1.95, "text": "ONE SUBNET", "color": "coral", "at": 0, "s": .34}]},
      badge=None, bullets=[], q=[[2, 640, 470]], mech=[1, "FIRST-MATCH STEERING", 2.5],
      kw=["one subnet", "first-match steering", "!what does that mean", "one question"], lines=[
  "How do you firewall one subnet without hairpinning every VPC?",
  "On AWS Transit Gateway, that now has a name: first-match steering.",
  "Wait, what does that mean? Doesn't a Transit Gateway just route on destination?",
  "It did. And that one question shaped how we built inspection.",
 ]),
 dict(id="old1", visual="pbr", params={**G, "flows": flows((A_INSP_DX, "coral", 0), (B_INSP_VPN, "coral", 1), (INSPECT, "coral", 2)),
      "hl": {"insp": 1}, "tags": [["DESTINATION-ONLY ROUTE TABLES", "coral"]]},
      badge="THE OLD WAY", warn=True, bullets=[], q=[[2, 640, 470]],
      kw=["where", "extra routing hops", "!what changed"], close=[0], lines=[
  "A route table asks one question: where is this packet going?",
  "To steer by anything else, AWS says designs often needed multiple VPCs, with extra routing hops.",
  "So what changed?",
 ]),
 dict(id="news1", visual="checklist", params={"items": ["GA: July 2026", "GovCloud: Dec 14", "No extra charge", "5-tuple match"], "top": 2.2, "gap": 1.08},
      badge="POLICY-BASED ROUTING", bullets=[], q=[[4, 640, 300]],
      kw=["generally available", "GovCloud", "no charge", "5-tuple", "!how"], close=[0], lines=[
  "Policy-based routing. In late July, AWS made it generally available on Transit Gateway, in all commercial Regions.",
  "On December fourteenth, it reached both A W S GovCloud U S Regions.",
  "It adds no charge beyond standard Transit Gateway pricing.",
  "And it looks at the five-tuple: source and destination address, source and destination port, and protocol.",
  "So how does a Transit Gateway decide on more than the destination?",
 ]),
 dict(id="how1", visual="pbr", params={**G, "flows": flows((INSPECT, "gold", 1)), "hl": {"spA": 1, "tgw": 2},
      "ptable": {"title": "POLICY TABLE", "note": "AWS DOC EXAMPLE", "rows": DOC_ROWS}},
      badge="A POLICY TABLE", bullets=[], q=[[4, 900, 470]],
      kw=["policy table", "in place of", "Empty fields", "route table", "!which rule wins"], close=[0], lines=[
  "With a policy table.",
  "You associate it with a Transit Gateway attachment, in place of a route table.",
  "Each rule can match source and destination CIDR, ports, and protocol. Empty fields match anything.",
  "And each rule points to a route table, not to a next hop.",
  "So when two rules match the same packet, which rule wins?",
 ]),
 dict(id="order1", visual="pbr", params={**G, "flows": flows((INSPECT, "gold", 2), (DIRECT, "teal", 3)), "hl": {"insp": 2},
      "ptable": {"title": "POLICY TABLE", "note": "AWS DOC EXAMPLE", "rows": DOC_ROWS, "hit": [[0, 2], [1, 3]]}},
      badge="FIRST MATCH WINS", bullets=[], q=[[4, 900, 470]],
      kw=["first one", "first match", "rule 100", "Rule 200", "!what happens next"], close=[0], lines=[
  "The first one, by rule number.",
  "Rules run in ascending order, from one to fifty thousand, and the first match stops the search.",
  "In the AWS example, rule one hundred sends source ten dot one dot ten dot zero slash twenty-four to a firewall route table.",
  "Rule two hundred matches everything else, and sends it to the default route table.",
  "So once a packet lands in that firewall route table, what happens next?",
 ]),
 dict(id="path1", visual="pbr", params={**G, "flows": flows((INSPECT, "gold", 1)), "hl": {"insp": 2, "tgw": 3},
      "marks": [{"x": 0.0, "y": 2.95, "text": "INSPECTED", "color": "gold", "at": 2, "s": .24}],
      "tags": [["NORMAL DESTINATION LOOKUP", "teal"]]},
      badge="AFTER THE MATCH", bullets=[], q=[[4, 640, 470]],
      kw=["Normal routing", "destination", "inspects", "firewall attachment", "!reply"], close=[0], lines=[
  "Normal routing takes over.",
  "The chosen route table forwards on destination, as always. Here, to the inspection VPC attachment.",
  "The firewall inspects the traffic and hands it back to the Transit Gateway.",
  "Then the Transit Gateway does a normal destination lookup, in the route table associated with the firewall attachment.",
  "But what about the reply, coming back the other way?",
 ]),
 dict(id="sym1", visual="pbr", params={**G, "flows": flows((INSPECT, "gold", 0), (BACK, "teal", 1)), "hl": {"insp": 2},
      "marks": [{"x": -3.3, "y": -2.05, "text": "FORWARD + REVERSE RULE", "color": "teal", "at": 1, "s": .3}],
      "tags": [["SAME FIREWALL, BOTH DIRECTIONS", "gold"]]},
      badge="MIRROR THE RETURN", bullets=[], q=[[3, 640, 470]],
      kw=["stateful", "reverse rule", "appliance mode", "!one policy table"], close=[0], lines=[
  "That matters for stateful firewalls.",
  "In AWS's reference design, every forward rule has a matching reverse rule, so replies follow the same path.",
  "And appliance mode keeps both directions of a flow on the same firewall endpoint.",
  "So what else can one policy table do?",
 ]),
 dict(id="uses1", visual="pbr", params={**G, "flows": flows((DIRECT, "teal", 2), (INSPECT, "gold", 3), (A_DX, "blue", 4), (B_VPN, "blue", 4)),
      "hl": {"dx": 4, "vpn": 4, "insp": 3},
      "ptable": {"title": "ONE POLICY TABLE", "note": "AWS REFERENCE DESIGN", "rows": REF_ROWS, "hit": [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5]]}},
      badge="FIVE PATTERNS", bullets=[], q=[[6, 900, 470]],
      kw=["five patterns", "trusted", "TCP 3306", "east-west", "Direct Connect", "catch-all", "!matches nothing"], close=[0], lines=[
  "In AWS's reference design, one table carries five patterns.",
  "A trusted host pair that skips inspection.",
  "Approved T C P thirty-three oh six database replication that goes direct, with a matching rule for the replies.",
  "Other spoke-to-spoke traffic, inspected east-west.",
  "Spoke A out over Direct Connect, Spoke B over the V P N.",
  "And a catch-all that sends everything else to inspection.",
  "But what happens to a packet that matches nothing at all?",
 ]),
 dict(id="drop1", visual="pbr", params={**G, "flows": flows((["spB", [-1.6, -0.6]], "coral", 0)), "hl": {"spB": 0},
      "marks": [{"x": -1.2, "y": -0.2, "text": "DROPPED", "color": "coral", "at": 1, "s": .28},
                {"x": -3.3, "y": -2.0, "text": "NO MATCHING RULE", "color": "coral", "at": 0, "s": .22}],
      "tags": [["IMPLICIT DENY", "coral"]]},
      badge="NO MATCH", warn=True, bullets=[], q=[[5, 640, 470]],
      kw=["dropped", "implicit deny", "PacketDropCountNoPolicy", "packets-lost-no-policy", "catch-all", "!day one"], close=[0], lines=[
  "It's dropped.",
  "Unmatched traffic on a policy table attachment hits an implicit deny.",
  "You'll see it in the Packet Drop Count No Policy metric.",
  "And Transit Gateway flow logs have a field for it: packets lost, no policy.",
  "AWS's advice: end with a catch-all rule if unmatched traffic should reach a route table instead.",
  "So what else can bite you on day one?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["VPN: BGP goes quiet", "Detach RT first", "Fragments: CIDR rule", "20 tables, 200 rules"], "top": 2.2, "gap": 1.08},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]],
      kw=["Four checks", "stops advertising", "disassociate", "fragmented", "20 policy tables", "!common"], close=[0], lines=[
  "Four checks before you associate anything.",
  "One: put a policy table on a site-to-site V P N or Connect attachment, and the Transit Gateway stops advertising B G P routes to that peer. Direct Connect keeps advertising its allowed prefixes.",
  "Two: disassociate the route table first, or the association fails.",
  "Three: port and protocol rules may not apply to fragmented packets, so add C I D R-only rules for fragments.",
  "Four: quotas. Twenty policy tables per Transit Gateway, not adjustable, and two hundred customer rules by default, which you can raise.",
  "Notice what those four have in common?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Match the 5-tuple", "Pick a route table", "Mirror the return", "End with catch-all", "Check BGP first"], "top": 2.4, "gap": .95},
      badge="THE PATH", bullets=[], kw=["didn't write", "5-tuple", "route table", "return", "catch-all", "BGP"], close=[0], lines=[
  "Each one is about traffic you didn't write a rule for.",
  "So here's the path: match the five-tuple.",
  "Pick the route table.",
  "Mirror the return.",
  "End with a catch-all.",
  "And check B G P before you associate.",
 ]),
 dict(id="end1", visual="pbr", params={**G, "flows": flows((INSPECT, "gold", 0), (DIRECT, "teal", 0), (A_DX, "blue", 0), (B_VPN, "blue", 0)),
      "hl": {"insp": 0, "tgw": 1}, "marks": [{"x": -3.3, "y": 1.95, "text": "ONE RULE", "color": "teal", "at": 0, "s": .34}]},
      badge="THE TAKEAWAY", bullets=[], kw=["one subnet", "one rule", "comments"], close=[1], lines=[
  "So, how do you firewall one subnet without hairpinning every VPC?",
  "You give it one rule, mirror the return, and let a catch-all decide the rest, in a table that runs top to bottom.",
  "Which flow would you pull out of your inspection path first? Tell me in the comments.",
 ]),
]

BLOG = {"title": "TGW POLICY-BASED ROUTING", "subtitle": "Inspect the flows that need it, not every VPC",
        "before": "ROUTE TABLES: steer by destination only", "after": "POLICY TABLE: 5-tuple rules, first match wins",
        "before_scene": "old1", "after_scene": "end1",
        "credit": "Based on: Introducing policy-based routing for AWS Transit Gateway, AWS"}

CREDIT = "Based on: \"Introducing policy-based routing for AWS Transit Gateway\" (AWS Networking blog) and the AWS Transit Gateway user guide"
CREDIT_SCENES = ["hook1", "old1", "how1", "order1", "path1", "sym1", "uses1", "drop1", "end1"]

HOOK = {"tag": "AWS TRANSIT GATEWAY", "line1": "FIREWALL ONE SUBNET", "line2": "NOT EVERY VPC", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
