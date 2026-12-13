# "Microsegment a live ACI fabric without changing one IP": EPG-to-ESG migration, as a Cisco ACI design scenario.
# Sources: Cisco white paper "Cisco ACI Endpoint Security Group (ESG) Design Guide" (Pseudo Co migration, selectors, precedence, FAQ);
# Cisco Blogs "ACI Segmentation and Migrations Made Easier with Endpoint Security Groups (ESG)" (J. Horbacewicz, 2023: catch-all ESG,
# contract inheritance, fault F3602, finishing the migration); Cisco APIC Release Notes 6.2(3) (known issue CSCvy07935, blog only).
# Open-loop structure (house style since 2026-12-10): hook question -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the "aci" visual (cx 0): x -6..6, y -2.4..3.0

VRF = {"x": -1.85, "y": 0.5, "w": 8.9, "h": 3.5, "color": "blue", "label": "VRF vrf-01", "fill": .1}
def ESG_ALL(at): return {"x": -1.8, "y": 0.75, "w": 8.5, "h": 2.85, "color": "gold", "label": "ESG all-network-segments", "lx": 3.6, "at": at, "fill": .14}
def ESG_APP(at): return {"x": -0.3, "y": -0.15, "w": 5.65, "h": 1.0, "color": "teal", "label": "ESG online-boutique", "ly": -1.42, "at": at, "fill": .26}
def ESG_CORE(at): return {"x": -4.8, "y": -0.15, "w": 2.85, "h": 1.0, "color": "coral", "label": "ESG core-services", "ly": -1.42, "at": at, "fill": .22}
NODES = [
 {"id": "e30", "label": "EPG VLAN30", "kind": "epg", "x": -4.8, "y": 1.6},
 {"id": "e10", "label": "EPG VLAN10", "kind": "epg", "x": -1.8, "y": 1.6},
 {"id": "e20", "label": "EPG VLAN20", "kind": "epg", "x": 1.2, "y": 1.6},
 {"id": "vm3", "label": "CORE SVC VM", "kind": "vm", "x": -4.8, "y": -0.15},
 {"id": "vm1", "label": "BOUTIQUE VM", "kind": "vm", "x": -1.8, "y": -0.15},
 {"id": "vm2", "label": "BOUTIQUE VM", "kind": "vm", "x": 1.2, "y": -0.15},
 {"id": "ext", "label": "REMOTE USERS", "kind": "extepg", "x": 4.6, "y": -0.15},
]
LINKS = [["e10", "vm1"], ["e20", "vm2"], ["e30", "vm3"]]
def A(zones, **kw): return {"zones": [VRF] + zones, "nodes": NODES, "links": LINKS, **kw}
OPEN = [{"path": ["vm1", [-0.3, 0.55], "vm2"], "color": "coral", "at": 0}, {"path": ["vm3", [-3.3, -0.85], "vm1"], "color": "coral", "at": 0},
        {"path": ["vm2", [-0.3, -1.0], [-3.3, -1.0], "vm3"], "color": "coral", "at": 0}]
C_USERS = {"path": ["ext", [2.9, 0.45], "vm2"], "color": "teal", "at": 2}
C_CORE = {"path": ["vm1", [-3.3, 0.45], "vm3"], "color": "teal", "at": 3}

SCENES = [
 dict(id="hook1", visual="aci", params=A([], flows=OPEN, hl={"vm1": 0, "vm2": 0, "vm3": 0}, tags=[["vzAny: PERMIT ALL", "coral"]]),
      badge=None, bullets=[], q=[[2, 640, 560]], mech=[1, "CATCH-ALL ESG FIRST", 2.5], kw=["microsegment", "catch-all", "!split it apart", "moving the endpoints"], lines=[
  "How do you microsegment a live A C I fabric without changing one I P?",
  "Cisco's design guide starts with a catch-all E S G.",
  "Wait. You group everything together to split it apart?",
  "Yes. Because the hard part isn't writing rules. It's moving the endpoints without breaking them.",
 ]),
 dict(id="why1", visual="aci", params=A([], flows=[{**f, "at": 3} for f in OPEN], hl={"e10": 1, "e20": 1, "e30": 1, "vm1": 4, "vm2": 4}, tags=[["SECURITY = SUBNET", "coral"]]),
      badge="WHERE MANY FABRICS START", bullets=[(1, "1 bridge domain = 1 EPG"), (2, "EPG lives in one BD"), (3, "vzAny keeps it all open")],
      q=[[4, 640, 560]], kw=["network-centric", "one bridge domain", "one bridge domain", "vzAny", "!one rule"], close=[0], lines=[
  "Because of where many fabrics start: network-centric.",
  "In the guide's example, Pseudo Co maps one bridge domain to one E P G, per VLAN.",
  "An E P G is tied to one bridge domain, so security follows the subnet.",
  "And a v z Any contract keeps everything open inside the V R F.",
  "So when one app's V Ms sit in different VLANs, how do you put one rule around them?",
 ]),
 dict(id="esg1", visual="aci", params=A([ESG_APP(1)], flows=[{"path": ["vm1", [-0.3, 0.45], "vm2"], "color": "teal", "at": 3}], hl={"vm1": 1, "vm2": 1, "e10": 2, "e20": 2}),
      badge="WHAT AN ESG IS", bullets=[(1, "Endpoints within a VRF"), (2, "Forwarding: EPG / BD"), (3, "Between ESGs: contract")],
      q=[[4, 640, 560]], kw=["boundary", "within a VRF", "Security moves", "contract", "!end up"], close=[0], lines=[
  "You stop using the subnet as the boundary.",
  "An Endpoint Security Group is a collection of endpoints within a V R F, across bridge domains and subnets.",
  "Forwarding stays with the E P G and bridge domain. Security moves to the E S G.",
  "Inside one E S G, endpoints talk freely. Between E S Gs, you need a contract.",
  "But how does an endpoint end up in an E S G at all?",
 ]),
 dict(id="sel1", visual="loop", params={"items": ["EPG SELECTOR", "TAG SELECTOR", "IP SUBNET"]},
      badge="THREE SELECTORS", bullets=[], q=[[5, 640, 330]], kw=["selectors", "whole EPG", "VM tag", "prefix", "beats", "!goes first"], close=[0], lines=[
  "Through selectors.",
  "An E P G selector pulls in a whole E P G.",
  "A tag selector matches endpoints by MAC address, I P, V M name or V M tag.",
  "An I P subnet selector matches a prefix.",
  "For routed traffic, an endpoint I P or subnet match beats an E P G selector.",
  "So in a live migration, which one goes first?",
 ]),
 dict(id="step1", visual="aci", params=A([ESG_ALL(1)], flows=[{"path": ["vm1", [-0.3, 0.55], "vm2"], "color": "gold", "at": 2}, {"path": ["vm3", [-3.3, -0.85], "vm1"], "color": "gold", "at": 2}],
      hl={"e10": 1, "e20": 1, "e30": 1}, tags=[["CLASS ID REWRITTEN", "gold"]]),
      badge="STEP 1: CATCH-ALL ESG", bullets=[(1, "EPG selectors: every EPG"), (2, "Class ID = the ESG's"), (4, "Brief drop: window")], warn=False,
      q=[[5, 640, 560]], kw=["bluntest", "all network segments", "class ID", "no longer needed", "!momentary drop", "!buy you"], close=[0], lines=[
  "The bluntest one, the E P G selector.",
  "Step one maps every E P G into one catch-all E S G, called all network segments.",
  "That rewrites each E P G's class ID to the E S G's class ID.",
  "Inside one E S G, traffic is permitted without a contract, so the v z Any contract is no longer needed.",
  "Cisco warns this causes a momentary drop in traffic, so book a change window.",
  "But nothing is segmented yet. So what did step one buy you?",
 ]),
 dict(id="step2", visual="aci", params=A([ESG_ALL(0), ESG_APP(2)], hl={"vm1": 2, "vm2": 2}, tags=[["SAME IPs · SAME EPGs", "teal"]]),
      badge="STEP 2: TAG SELECTORS", bullets=[(2, "vCenter tag: Function"), (4, "Tag collection on VMM"), (4, "EPG: allow micro-seg.")],
      q=[[5, 640, 560]], kw=["already in an ESG", "carves the app out", "Function", "keep their I Ps", "tag collection", "!allowed back in"], close=[0], lines=[
  "A safe starting point: every endpoint is already in an E S G, and nothing broke.",
  "Now step two carves the app out with tag selectors.",
  "In the guide, a V Center V M tag called Function pulls the boutique's V Ms into their own E S G.",
  "The V Ms keep their I Ps and their E P Gs. Only the security group changes.",
  "It needs tag collection on the V M M domain, and Allow Micro-Segmentation on the E P G.",
  "Now the app sits in its own group. So who's allowed back in?",
 ]),
 dict(id="step3", visual="aci", params=A([ESG_ALL(0), ESG_APP(0), ESG_CORE(3)], flows=[C_USERS, C_CORE], hl={"vm1": 1, "ext": 2, "vm3": 3}, tags=[["CONTRACTS BETWEEN ESGs", "teal"]]),
      badge="STEP 3: CONTRACTS", bullets=[(1, "Boutique ESG provides"), (2, "Consumers: catch-all, users"), (3, "Boutique consumes core")],
      q=[[5, 640, 560]], kw=["consumes a contract", "provides", "external EPG", "core services", "!can't", "!inside"], close=[0], lines=[
  "Only whoever consumes a contract.",
  "Step three adds contracts between E S Gs. The online boutique E S G provides one.",
  "Its consumers are the catch-all E S G, a monitoring E S G, and an L3Out external E P G for remote users.",
  "A second contract lets the boutique consume core services.",
  "And you can't put a contract between an E S G and an E P G.",
  "So traffic between groups is now explicit. But what about traffic inside the boutique?",
 ]),
 dict(id="step4", visual="aci", params=A([ESG_ALL(0), ESG_APP(0), ESG_CORE(0)], flows=[{"path": ["vm1", [-0.3, 0.45], "vm2"], "color": "coral", "at": 2}, {"path": ["vm2", [-0.3, -0.75], "vm1"], "color": "teal", "at": 3}],
      hl={"vm1": 2, "vm2": 2}, tags=[["INTRA-ESG ISOLATION: ENFORCED", "coral"]]),
      badge="STEP 4: INSIDE THE ESG", warn=True, bullets=[(1, "Default: permit all inside"), (2, "Enforced: block all"), (3, "Intra-ESG contract: ports")],
      q=[[4, 640, 560]], kw=["still open", "permit all", "!blocked", "intra ESG contract", "!bite you"], close=[0], lines=[
  "Inside, it's still open.",
  "By default, communication within an E S G is permit all.",
  "Set intra E S G isolation to enforced, and all traffic inside the group is blocked.",
  "Then add an intra E S G contract to open only the ports the app needs.",
  "Four steps, and no re-addressing. So what can still bite you?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["Selectors: 5.2(1)+", "Same tenant", "F3602: finish it", "VM tags: R/W VMM"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[6, 1150, 420]], kw=["four checks", "5.2(1)", "same tenant", "F3602", "same filters", "read-write", "!in common"], close=[0], lines=[
  "Four checks, from Cisco's own documents.",
  "One: E P G and tag selectors need A C I five point two one or later.",
  "Two: an E P G selector only matches E P Gs in the same tenant as the E S G.",
  "Three: E P Gs pulled in by a selector inherit their old contracts, and the A P I C raises fault F thirty-six oh two until you migrate the rest.",
  "To finish, give the E S Gs a contract with the same filters, which takes precedence, then remove the old one.",
  "Four: V M name and V M tag selectors need read-write V M M integration.",
  "Now step back. What did all four steps have in common?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["All EPGs: 1 ESG", "Tag the app out", "Contracts between", "Lock the inside"]},
      badge="THE WHOLE PATH", bullets=[], kw=["never forwarding", "catch-all", "tag the app out", "between ESGs", "lock down"], close=[0], lines=[
  "Each one changed security, and never forwarding.",
  "One: every E P G into one catch-all E S G.",
  "Two: tag the app out.",
  "Three: contracts between E S Gs.",
  "Four: lock down the inside.",
 ]),
 dict(id="end1", visual="aci", params=A([ESG_ALL(0), ESG_APP(0), ESG_CORE(0)], flows=[{**C_USERS, "at": 0}, {**C_CORE, "at": 0}], hl={"vm1": 0, "vm2": 0}, tags=[["IPs CHANGED: 0", "teal"]]),
      badge="THE TAKEAWAY", bullets=[(1, "Group first, then carve")], kw=["without changing one IP", "Group everything first", "first"], close=[1], lines=[
  "So, how do you microsegment a live A C I fabric without changing one I P?",
  "Group everything first, then carve out by tag. The I Ps never move. Only the security groups do.",
  "Which E P G would you migrate first? Tell me in the comments.",
 ]),
]

BLOG = {"title": "MICROSEGMENT ACI", "subtitle": "EPG to ESG without changing one IP",
        "before": "BEFORE: one EPG per VLAN, vzAny permits all", "after": "AFTER: ESGs by tag, contracts between them",
        "before_scene": "why1", "after_scene": "step3",
        "credit": "Based on: Cisco ACI Endpoint Security Group (ESG) Design Guide, Cisco"}

CREDIT = "Based on: Cisco ACI Endpoint Security Group (ESG) Design Guide, Cisco"
CREDIT_SCENES = ["hook1", "why1", "esg1", "step1", "step2", "step3", "step4", "end1"]

HOOK = {"tag": "CISCO ACI · ESG", "line1": "MICROSEGMENT LIVE ACI", "line2": "WITHOUT CHANGING IPs", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
