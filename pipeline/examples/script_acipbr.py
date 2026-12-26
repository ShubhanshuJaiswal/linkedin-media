# "Your firewall sees every east-west flow?": Cisco ACI policy-based redirect (PBR) service graph as a data center design scenario,
# pegged to Cisco's PBR service graph design white paper update (Updated: December 7, 2026).
# Sources: Cisco white paper "Cisco Application Centric Infrastructure Policy-Based Redirect Service Graph Design" (c11-739971,
# updated Dec 7, 2026: overview, requirements, dataplane programming, symmetric PBR, tracking, threshold, resilient hashing, backup PBR);
# Cisco TechNote "Troubleshoot ACI Policy Based Redirect" (218047: packet flow checkpoints, redir zoning rule, show service redir info).
# Open-loop structure: hook -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the new "acipbr" visual (cx 0): x -6..6, y -1.9..3.0.

NODES = [
 {"id": "sp1", "label": "SPINE 1", "kind": "spine", "x": -2.0, "y": 2.55},
 {"id": "sp2", "label": "SPINE 2", "kind": "spine", "x": 2.0, "y": 2.55},
 {"id": "l1", "label": "LEAF 1", "kind": "leaf", "x": -4.6, "y": 0.75},
 {"id": "l2", "label": "SERVICE LEAF", "kind": "sleaf", "x": 0.0, "y": 0.75},
 {"id": "l3", "label": "LEAF 3", "kind": "leaf", "x": 4.6, "y": 0.75},
 {"id": "cli", "label": "CLIENT EPG", "kind": "vm", "x": -4.6, "y": -1.15},
 {"id": "fwa", "label": "FIREWALL A", "kind": "fw", "x": -1.25, "y": -1.15},
 {"id": "fwb", "label": "FIREWALL B", "kind": "fw", "x": 1.25, "y": -1.15},
 {"id": "web", "label": "WEB EPG", "kind": "vm", "x": 4.6, "y": -1.15},
]
LINKS = [["sp1", "l1"], ["sp1", "l2"], ["sp1", "l3"], ["sp2", "l1"], ["sp2", "l2"], ["sp2", "l3"],
         ["l1", "cli"], ["l2", "fwa"], ["l2", "fwb"], ["l3", "web"]]
G = {"nodes": NODES, "links": LINKS}
DIRECT = ["cli", "l1", "sp1", "l3", "web"]
TO_FW = ["cli", "l1", "sp1", "l2", "fwa"]
FROM_FW = ["fwa", [-0.35, -0.2], "l2", "sp2", "l3", "web"]
RET_IN = ["web", "l3", "sp2", "l2", "fwa"]
RET_OUT = ["fwa", [-0.35, -0.2], "l2", "sp1", "l1", "cli"]
TO_FWB = ["cli", "l1", "sp1", "l2", "fwb"]
PROXY = ["cli", "l1", "sp1"]
GW_ALL = ["cli", "l1", "sp1", "l2", "fwa"]
def M(x, y, text, color, at, s=.24): return {"x": x, "y": y, "text": text, "color": color, "at": at, "s": round(s * 1.3, 3)}
CREDIT_TXT = "Based on: Cisco ACI Policy-Based Redirect Service Graph Design White Paper, Cisco"

SCENES = [
 dict(id="hook1", visual="acipbr", params={**G, "flows": [{"path": TO_FW, "color": "teal", "at": 0}, {"path": FROM_FW, "color": "teal", "at": 0},
      {"path": DIRECT, "color": "gold", "at": 0}], "hl": {"fwa": 0, "l2": 1},
      "marks": [M(-1.25, -1.9, "HTTP: REDIRECTED", "teal", 0), M(4.6, 1.5, "OTHER: DIRECT", "gold", 0)]},
      badge=None, bullets=[], q=[[2, 240, 170]], mech=[1, "REDIRECT BY CONTRACT", 2.5],
      kw=["every east-west flow", "redirect by contract", "!moves packets", "gateway", "big deal"], lines=[
  "Your firewall doesn't need to see every east-west flow.",
  "In Cisco A C I, the fix is redirect by contract.",
  "Wait. A contract that moves packets?",
  "Yes. And the servers never change their default gateway.",
  "So why is that such a big deal?",
 ]),
 dict(id="old1", visual="acipbr", params={**G, "flows": [{"path": GW_ALL, "color": "coral", "at": 1}, {"path": FROM_FW, "color": "coral", "at": 1},
      {"path": TO_FWB, "color": "coral", "at": 2}], "hl": {"fwa": 1, "fwb": 2},
      "marks": [M(-1.25, -1.9, "DEFAULT GATEWAY?", "coral", 1), M(2.9, -0.15, "VRF SANDWICH?", "coral", 2), M(4.6, 1.5, "EVERY FLOW", "coral", 3)]},
      badge="THE CLASSIC WAY", warn=True, bullets=[], q=[[4, 240, 170]], close=[0],
      kw=["every flow", "default gateway", "V R F sandwich", "!crosses it", "only some"], lines=[
  "Because the classic way puts a firewall in the path of every flow between two zones.",
  "You make it the servers' default gateway.",
  "Or you build a V R F sandwich around it.",
  "Either way, every flow between those zones crosses it.",
  "So how does A C I pick out only some of the traffic?",
 ]),
 dict(id="contract1", visual="acipbr", params={**G, "flows": [{"path": TO_FW, "color": "teal", "at": 3}, {"path": FROM_FW, "color": "teal", "at": 3},
      {"path": DIRECT, "color": "gold", "at": 4}], "hl": {"cli": 1, "web": 1, "fwa": 3},
      "marks": [M(-4.6, -1.9, "CONSUMER", "blue", 1), M(4.6, -1.9, "PROVIDER", "blue", 1),
                M(-0.9, -1.9, "SUBJECT 1: HTTP + GRAPH", "teal", 2, .22), M(4.2, 1.5, "SUBJECT 2: PERMIT ALL", "gold", 3, .22)]},
      badge="THE CONTRACT DECIDES", bullets=[], q=[[5, 240, 170]], close=[0],
      kw=["contract", "consumer", "service graph", "permit all", "straight", "!which switch"], lines=[
  "It reads the contract between two E P Gs, as Cisco's P B R design white paper, updated December seventh, lays out.",
  "Here, the client E P G is the consumer, and the web E P G is the provider.",
  "Cisco's example uses two subjects. H T T P gets a P B R service graph.",
  "A second subject permits all traffic, with no graph.",
  "So only H T T P is redirected. Everything else goes straight across the fabric.",
  "But which switch actually does the redirect?",
 ]),
 dict(id="leaf1", visual="acipbr", params={**G, "flows": [{"path": PROXY, "color": "gold", "at": 2}, {"path": ["sp1", "l3"], "color": "gold", "at": 3}],
      "hl": {"l1": 2, "sp1": 2, "l3": 3},
      "marks": [M(-2.0, 3.3, "SPINE PROXY", "gold", 2), M(4.2, 1.5, "BOTH CLASS IDs: PBR", "teal", 3, .22), M(-4.2, 1.5, "LEARNED: PBR HERE", "teal", 4, .22)]},
      badge="WHICH LEAF?", bullets=[], q=[[5, 240, 170]], close=[0],
      kw=["knows both sides", "contract filter", "spine proxy", "class I Ds", "learns", "!at the packet level"], lines=[
  "The leaf that knows both sides.",
  "Redirection depends on the source E P G, the destination E P G, and the contract filter.",
  "If leaf one hasn't learned the destination yet, the packet goes to the spine proxy.",
  "Then leaf three resolves both class I Ds and performs the redirect.",
  "Once leaf one learns the destination, it can redirect the traffic itself.",
  "So what does redirect actually mean, at the packet level?",
 ]),
 dict(id="mac1", visual="acipbr", params={**G, "flows": [{"path": TO_FW, "color": "teal", "at": 1}, {"path": FROM_FW, "color": "teal", "at": 3}],
      "hl": {"l1": 1, "fwa": 1, "l2": 3},
      "marks": [M(-4.1, 1.5, "DST MAC -> FIREWALL", "teal", 1, .22), M(-2.0, 3.3, "ACTION: REDIR", "gold", 2),
                M(-1.25, -1.9, "OWN ROUTING TABLE", "teal", 3, .22)]},
      badge="A MAC REWRITE", bullets=[], q=[[5, 240, 170]], close=[0],
      kw=["rewrite", "destination MAC", "redirect action", "routing table", "!the reply"], lines=[
  "A rewrite.",
  "The leaf rewrites the destination MAC address to the firewall's MAC.",
  "In the leaf's zoning rules, that entry carries a redirect action pointing at a destination group.",
  "The firewall routes the packet with its own routing table and hands it back to the fabric.",
  "No server touched its gateway. So what happens to the reply?",
 ]),
 dict(id="sym1", visual="acipbr", params={**G, "flows": [{"path": TO_FW, "color": "teal", "at": 1}, {"path": TO_FWB, "color": "gold", "at": 1},
      {"path": RET_IN, "color": "teal", "at": 3}, {"path": RET_OUT, "color": "teal", "at": 3}], "hl": {"fwa": 1, "fwb": 1, "l2": 2},
      "marks": [M(0.0, 1.5, "HASH: SRC IP + DST IP + PROTO", "gold", 2, .2), M(-1.25, -1.9, "SAME NODE BACK", "teal", 3),
                M(2.9, -0.15, "9300-EX / FX+", "blue", 4)]},
      badge="SYMMETRIC PBR", bullets=[], q=[[5, 240, 170]], close=[0],
      kw=["same firewall", "symmetric P B R", "source IP", "consumer side", "E X or F X", "!dies"], lines=[
  "The reply has to reach the same firewall that saw the request.",
  "With several firewalls, symmetric P B R hashes each flow across them.",
  "The default hash is the source I P, the destination I P, and the protocol number.",
  "So the reply lands on the same node, and comes back into the fabric from the firewall's consumer side.",
  "Symmetric P B R needs Nexus ninety-three hundred E X or F X leaves, or newer.",
  "But what happens when one firewall dies?",
 ]),
 dict(id="track1", visual="acipbr", params={**G, "flows": [{"path": TO_FWB, "color": "teal", "at": 3}], "hl": {"fwb": 3},
      "down": {"fwa": 1}, "downLabel": "DOWN",
      "marks": [M(0.0, 1.5, "ICMP / TCP / HTTP PROBES", "gold", 1, .22), M(2.9, -0.15, "ONLY ITS FLOWS MOVE", "teal", 3, .22),
                M(-1.25, -1.9, "BACKUP PBR: 4.2", "blue", 4, .22)]},
      badge="WHEN A NODE FAILS", warn=True, bullets=[], q=[[5, 240, 170]], close=[0],
      kw=["Tracking", "H T T P", "!stops getting traffic", "Resilient hashing", "backup P B R policy", "!too many"], lines=[
  "Tracking catches it.",
  "The fabric probes each firewall with I C M P, T C P, or, from release five point two, H T T P.",
  "A destination that fails its probe stops getting traffic.",
  "With resilient hashing, only the flows that went through the failed node move to another one.",
  "From release four point two, a backup P B R policy can take those flows instead.",
  "And if too many firewalls fail?",
 ]),
 dict(id="thr1", visual="checklist", params={"items": ["Min / max %", "Permit (default)", "Deny", "Bypass"]},
      badge="THRESHOLD", warn=True, bullets=[], q=[[4, 1150, 420]], close=[0],
      kw=["threshold", "percentage", "Permit", "deny", "!before you turn it on"], lines=[
  "A threshold decides.",
  "You set a minimum and maximum percentage of available destinations.",
  "Fall below it, and the down action applies. Permit is the default.",
  "You can also choose deny, or bypass the node entirely.",
  "So what has to be in place before you turn it on?",
 ]),
 dict(id="req1", visual="checklist", params={"items": ["L3 BD or L3Out", "Same VRF", "IP learning off", "Unicast only"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]], close=[0],
      kw=["Four checks", "L3Out", "third one", "dataplane", "!No multicast", "!prove"], lines=[
  "Four checks, from the white paper.",
  "One: the firewall sits in a layer three bridge domain, or from five point two, in an L three out.",
  "Two: it must be in the consumer or the provider V R F, never a third one.",
  "Three: endpoint dataplane I P learning is off on the firewall's bridge domain. Since three point one, A P I C sets that during graph deployment.",
  "Four: only unicast is redirected. No multicast, broadcast, or A R P.",
  "Configured. So how do you prove it's working?",
 ]),
 dict(id="cli1", visual="cli", params={"title": "ACI LEAF · VERIFY PBR", "note": "Troubleshoot ACI Policy Based Redirect, Cisco TechNote", "lines": [
      ["*leaf1# show zoning-rule scope 2752513", 1],
      ["! Action column: redir(destgrp-27)", 1],
      ["*leaf1# show service redir info", 2],
      ["! per destgrp: IP, MAC, VRF", 2]]},
      badge="PROVE IT", bullets=[], q=[[4, 1195, 130]], close=[0],
      kw=["Two commands", "zoning-rule", "destination group", "!never reaches", "path"], lines=[
  "Two commands on the leaf, from Cisco's troubleshooting guide.",
  "Show zoning rule lists the contract rules, and the redirect shows up in the action column.",
  "Show service redirect info lists each destination group's I P, MAC and V R F.",
  "If those are wrong, traffic never reaches the firewall, even with the right policy.",
  "Now step back. What path did that one H T T P packet take?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Contract filter", "Leaf rewrites MAC", "Firewall routes", "Same node, tracked"]},
      badge="THE WHOLE PATH", bullets=[], close=[0], kw=["Four stops", "picks", "rewrites", "back to the fabric", "same node"], lines=[
  "Four stops.",
  "The contract filter picks the traffic.",
  "A leaf rewrites the MAC.",
  "The firewall routes it back to the fabric.",
  "The hash keeps the reply on the same node.",
  "And tracking handles failure.",
 ]),
 dict(id="end1", visual="acipbr", params={**G, "flows": [{"path": TO_FW, "color": "teal", "at": 0}, {"path": FROM_FW, "color": "teal", "at": 0},
      {"path": DIRECT, "color": "gold", "at": 0}], "hl": {"fwa": 0},
      "marks": [M(-1.25, -1.9, "ONLY WHAT IT NEEDS", "teal", 1, .22), M(4.2, 1.5, "GATEWAYS: UNCHANGED", "gold", 1, .22)]},
      badge="THE TAKEAWAY", bullets=[], close=[1], kw=["every east-west flow", "contract", "comments"], lines=[
  "So, does your firewall need to see every east-west flow?",
  "No. Let the contract pick what it sees, and leave the servers' gateways where they are.",
  "Which flows would you redirect first? Tell me in the comments.",
 ]),
]

BLOG = {"title": "REDIRECT BY CONTRACT", "subtitle": "Cisco ACI policy-based redirect",
        "before": "CLASSIC: every flow crosses the firewall", "after": "PBR: only HTTP is redirected",
        "before_scene": "old1", "after_scene": "contract1",
        "credit": "Based on: Cisco ACI PBR Service Graph Design White Paper, Cisco"}

CREDIT = CREDIT_TXT
CREDIT_SCENES = ["hook1", "old1", "contract1", "leaf1", "mac1", "sym1", "track1", "end1"]

HOOK = {"tag": "CISCO ACI · PBR", "line1": "YOUR FIREWALL SEES", "line2": "EVERY EAST-WEST FLOW?", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
