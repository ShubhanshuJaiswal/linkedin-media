# "On a distributed transit gateway, your VPC gateway firewall never sees public subnets": VCF 9.1 NSX VPC "four gates"
# (subnet access mode, Transit Gateway connectivity policy, VPC north-south firewall, distributed firewall) as a VMware NSX / VCF design scenario.
# Sources: VMware Cloud Foundation Blog "VCF 9.1 VPC Networking, Part 5: Four Gates for VPC Traffic" (S. Qamar, A. Pillai, Dec 9, 2026);
# "VCF 9.1 VPC Networking, Part 6: The VPC North-South Firewall and Its Coverage" (Dec 18, 2026, incl. the five-flow worked example);
# "VCF Networking 9.1: Simpler VPC Connectivity Control" (D. Desmidt, May 15, 2026).
# Open-loop structure: hook -> named mechanism -> "?" beat -> loop chain (gate by gate, then the worked example) -> recap -> close.
# Layout for the new "vpcgates" visual (cx 0): x -6..6, y -2.4..3.0.

ZA = {"x": -3.25, "y": -0.6, "w": 5.4, "h": 2.9, "color": "teal", "label": "VPC-A", "fill": .14}
ZB = {"x": 1.55, "y": -0.75, "w": 2.7, "h": 2.0, "color": "blue", "label": "VPC-B", "fill": .14}
ZS = {"x": 4.5, "y": -0.75, "w": 2.9, "h": 2.0, "color": "gold", "label": "VPC-S", "fill": .12}
NODES = [
 {"id": "dc", "label": "DATA CENTER", "kind": "onprem", "x": -4.4, "y": 2.35},
 {"id": "dtgw", "label": "TRANSIT GW", "kind": "dtgw", "x": 0.0, "y": 2.35},
 {"id": "vna", "label": "VNA · N-S", "kind": "vna", "x": 4.3, "y": 2.35},
 {"id": "web", "label": "WEB · PUBLIC", "kind": "dfwvm", "x": -4.6, "y": 0.15},
 {"id": "app", "label": "APP · PRIVATE", "kind": "dfwvm", "x": -1.95, "y": 0.15},
 {"id": "db", "label": "DB · PRIVATE", "kind": "dfwvm", "x": -3.25, "y": -1.35},
 {"id": "vmb", "label": "VPC-B VM", "kind": "dfwvm", "x": 1.55, "y": -0.75},
 {"id": "dns", "label": "SHARED DNS", "kind": "dfwvm", "x": 4.5, "y": -0.75},
]
LINKS = [["dc", "dtgw"], ["dtgw", "vna"], ["dtgw", "web"], ["dtgw", "app"], ["dtgw", "vmb"], ["dtgw", "dns"], ["web", "db"], ["app", "db"]]
G = {"zones": [ZA, ZB, ZS], "nodes": NODES, "links": LINKS}

IN_WEB = ["dc", "dtgw", "web"]
APP_VNA = ["app", "dtgw", "vna"]
APP_DNS = ["app", "dtgw", "dns"]
B_WEB = ["vmb", [0.9, 1.5], "dtgw"]
DC_DB = ["dc", "dtgw", [-1.2, 1.4]]
DB_WEB = ["db", [-4.1, -0.8], "web"]

def g1(at=0, **k): return {"x": -0.95, "y": 1.25, "n": 1, "at": at, **k}
def g2(at=0, **k): return {"x": 1.75, "y": 2.35, "n": 2, "at": at, **k}
def g3(at=0, **k): return {"x": 4.3, "y": 1.6, "n": 3, "at": at, **k}
def g4(at=0, **k): return [{"x": n["x"], "y": n["y"] + .62, "n": 4, "at": at, **k} for n in NODES if n["kind"] == "dfwvm"]

CREDIT_TXT = "Based on: VCF 9.1 VPC Networking blog series, Parts 5 and 6, VMware"

SCENES = [
 dict(id="hook1", visual="vpcgates", params={**G, "flows": [{"path": IN_WEB, "color": "coral", "at": 0}, {"path": APP_VNA, "color": "teal", "at": 0}],
      "hl": {"web": 0, "vna": 0}, "gates": [g3(0)],
      "marks": [{"x": -4.75, "y": -0.5, "text": "NOT SENT TO VNA", "color": "coral", "at": 0, "s": .24}]},
      badge=None, bullets=[], q=[[2, 1100, 470]], mech=[1, "FOUR GATES", 2.5],
      kw=["!public subnets", "four gates", "!one firewall", "every path", "first gate"], lines=[
  "On a distributed transit gateway, your V P C gateway firewall misses public subnets.",
  "VMware's way to think about it: four gates.",
  "Wait, four gates? Isn't a V P C just one firewall?",
  "Four checkpoints, and only the last one sits on every path.",
  "So where does a packet meet the first gate?",
 ]),
 dict(id="gate1", visual="vpcgates", params={**G, "hl": {"db": 1, "dns": 1, "web": 2}, "gates": [g1(0)],
      "marks": [{"x": -3.25, "y": -2.0, "text": "PRIVATE-VPC", "color": "teal", "at": 1, "s": .24},
                {"x": 4.5, "y": -1.45, "text": "PRIVATE-TGW", "color": "gold", "at": 1, "s": .24},
                {"x": -4.75, "y": -0.5, "text": "PUBLIC", "color": "coral", "at": 2, "s": .24}]},
      badge="GATE 1: ACCESS MODE", bullets=[], q=[[3, 1100, 470]], close=[0],
      kw=["access mode", "same transit gateway", "!justification", "!may talk"], lines=[
  "At the subnet, before any firewall: gate one, the access mode.",
  "Private V P C stays inside its own V P C. Private T G W reaches V P Cs on the same transit gateway.",
  "Public reaches everything, so VMware says every public subnet needs a justification.",
  "But a route only makes traffic possible. Who decides which V P Cs may talk?",
 ]),
 dict(id="gate2", visual="vpcgates", params={**G, "flows": [{"path": B_WEB, "color": "coral", "at": 1}, {"path": ["vmb", "dtgw", "dns"], "color": "teal", "at": 1}],
      "hl": {"dtgw": 0}, "gates": [g2(0, shut=1)],
      "marks": [{"x": 1.55, "y": -1.45, "text": "ISOLATED", "color": "coral", "at": 1, "s": .24},
                {"x": 4.5, "y": -1.45, "text": "PROMISCUOUS", "color": "gold", "at": 1, "s": .24},
                {"x": -3.25, "y": -2.0, "text": "COMMUNITY (DEFAULT)", "color": "teal", "at": 1, "s": .22}]},
      badge="GATE 2: CONNECTIVITY POLICY", bullets=[], q=[[3, 1100, 470]], close=[0],
      kw=["connectivity policy", "default", "!east-west only", "!first real firewall"], lines=[
  "Gate two: a connectivity policy, on the transit gateway.",
  "Isolated reaches only promiscuous V P Cs. Community reaches its own group too, and community is the default.",
  "Policies never add reachability, and they're east-west only: an isolated V P C's public subnet is still reachable from outside.",
  "So neither gate looks at a port. Where's the first real firewall?",
 ]),
 dict(id="gate3", visual="vpcgates", params={**G, "flows": [{"path": APP_VNA, "color": "teal", "at": 1}], "hl": {"vna": 0},
      "gates": [g3(0, **{"pass": 1})],
      "marks": [{"x": 1.9, "y": 1.6, "text": "N-S SERVICES: ON", "color": "teal", "at": 1, "s": .22},
                {"x": 4.3, "y": 0.95, "text": "GW FIREWALL: ON", "color": "teal", "at": 1, "s": .22}]},
      badge="GATE 3: NORTH-SOUTH FIREWALL", bullets=[], q=[[3, 1100, 470]], close=[0],
      kw=["north-south firewall", "two switches", "vDefend", "!every packet"], lines=[
  "Gate three: the V P C north-south firewall, at the V P C edge.",
  "It needs two switches: north-south services in the connectivity profile, and gateway firewall activation in the security profile.",
  "Stateful rules, and the security profile strategies, need the v Defend firewall licence.",
  "So with both switches on, does it see every packet?",
 ]),
 dict(id="dtgw1", visual="vpcgates", params={**G, "flows": [{"path": IN_WEB, "color": "coral", "at": 1}, {"path": APP_VNA, "color": "teal", "at": 1}],
      "hl": {"vna": 1, "web": 1}, "gates": [g3(0)],
      "marks": [{"x": -4.75, "y": -0.5, "text": "NOT SENT TO VNA", "color": "coral", "at": 1, "s": .24},
                {"x": 4.3, "y": 0.95, "text": "PRIVATE ONLY", "color": "teal", "at": 1, "s": .24}]},
      badge="ON A DISTRIBUTED TGW", warn=True, bullets=[], q=[[3, 1100, 470]], close=[0],
      kw=["Not on a distributed", "!is not", "centralized", "!one gate"], lines=[
  "Not on a distributed transit gateway.",
  "There, only private subnet traffic is sent to the V N A. Public subnet and external I P traffic is not.",
  "And VMware's design guide lists the gateway firewall only for the centralized model.",
  "So who filters that public traffic? Only one gate is left.",
 ]),
 dict(id="dfw1", visual="vpcgates", params={**G, "flows": [{"path": IN_WEB, "color": "coral", "at": 2}, {"path": ["web", "dtgw", "dc"], "color": "teal", "at": 2}],
      "hl": {"web": 0, "app": 0, "db": 0, "vmb": 0, "dns": 0}, "gates": g4(0),
      "marks": [{"x": -1.8, "y": 1.55, "text": "IN: DROP", "color": "coral", "at": 2, "s": .24},
                {"x": -3.0, "y": 2.95, "text": "OUT: ALLOW", "color": "teal", "at": 2, "s": .24}]},
      badge="GATE 4: DISTRIBUTED FIREWALL", bullets=[], q=[[4, 1100, 470]], close=[0],
      kw=["every VM interface", "Provider rules", "!drop all inbound", "licence", "!a real packet"], lines=[
  "The distributed firewall, at every V M interface.",
  "Provider rules run first, then project rules, then V P C admin rules.",
  "A new V P C's defaults allow all outbound and drop all inbound, even on public subnets.",
  "That default needs a distributed firewall licence, and older V P Cs keep it off until someone turns it on.",
  "So which gate decides a real packet?",
 ]),
 dict(id="flows1", visual="vpcgates", params={**G, "flows": [{"path": IN_WEB, "color": "teal", "at": 1}, {"path": APP_DNS, "color": "teal", "at": 3}],
      "hl": {"web": 1, "dns": 3}, "gates": g4(1, **{"pass": 2}),
      "marks": [{"x": -4.75, "y": -0.5, "text": "443 RULE", "color": "teal", "at": 2, "s": .24},
                {"x": 4.5, "y": -1.45, "text": "PROVIDER DNS RULE", "color": "gold", "at": 3, "s": .22},
                {"x": 1.9, "y": 1.6, "text": "SOURCE NATTED", "color": "gold", "at": 3, "s": .22}]},
      badge="FLOWS 1 AND 2", bullets=[], q=[[4, 1100, 470]], close=[0],
      kw=["worked example", "No VNA", "!the flow dies", "translates", "!next door"], lines=[
  "VMware's worked example shows it, flow by flow.",
  "Flow one: outside to the public web V M on four forty-three. No V N A in the path.",
  "Only V P C A's four forty-three rule overrides the inbound drop. Without it, the flow dies.",
  "Flow two: app to shared D N S. The provider's rule runs first, with source any, because the gateway translates the app's address.",
  "So what about the V P C next door?",
 ]),
 dict(id="flows2", visual="vpcgates", params={**G, "flows": [{"path": B_WEB, "color": "coral", "at": 0}, {"path": DC_DB, "color": "coral", "at": 2},
      {"path": DB_WEB, "color": "gold", "at": 3}], "hl": {"vmb": 0, "db": 2},
      "gates": [g2(0, shut=0), g1(2, shut=2)],
      "marks": [{"x": 1.55, "y": -1.45, "text": "BLOCKED: GATE 2", "color": "coral", "at": 0, "s": .22},
                {"x": -2.7, "y": 1.55, "text": "NO ROUTE: GATE 1", "color": "coral", "at": 2, "s": .22},
                {"x": -5.1, "y": -1.75, "text": "YOUR RULES", "color": "gold", "at": 3, "s": .22}]},
      badge="FLOWS 3, 5 AND 4", bullets=[], q=[[4, 1100, 470]], close=[0],
      kw=["isolated", "Scope the source", "no route", "!write the rules", "!no gate sees"], lines=[
  "Flow three: V P C B tries the web V M. Gate two stops it: V P C B is isolated.",
  "Without that policy, the four forty-three from anywhere rule would let it in. Scope the source.",
  "Flow five: the data center tries the database. Gate one: no route to a private V P C subnet.",
  "Flow four, database to web inside V P C A, meets none of the first three gates. Don't count on defaults; write the rules.",
  "A different gate every time. But are there paths no gate sees?",
 ]),
 dict(id="gaps1", visual="vpcgates", params={"zones": [{"x": -2.9, "y": -0.5, "w": 5.0, "h": 2.6, "color": "blue", "label": "EXTENDED VLAN", "fill": .14},
      {"x": 2.6, "y": 2.3, "w": 6.4, "h": 1.15, "color": "gold", "label": "TRANSIT VLAN", "fill": .1, "ly": -1.75, "lx": 2.4}],
      "nodes": [{"id": "pgw", "label": "PHYSICAL GW", "kind": "pgw", "x": -3.9, "y": 2.3},
                {"id": "dtgw", "label": "TRANSIT GW", "kind": "dtgw", "x": 1.0, "y": 2.3},
                {"id": "srv", "label": "SERVER", "kind": "dvm", "x": 4.3, "y": 2.3},
                {"id": "bm", "label": "BARE METAL", "kind": "dvm", "x": -4.0, "y": -0.3},
                {"id": "vm1", "label": "VPC VM", "kind": "dfwvm", "x": -1.9, "y": -0.3}],
      "links": [["pgw", "dtgw"], ["dtgw", "srv"], ["pgw", "bm"], ["bm", "vm1"]],
      "flows": [{"path": ["bm", [-5.0, 1.2], "pgw"], "color": "coral", "at": 1}],
      "hl": {"bm": 1, "srv": 2}, "gates": [{"x": -1.9, "y": 0.32, "n": 4, "at": 0, "color": "teal"}],
      "marks": [{"x": -4.0, "y": -1.05, "text": "NO DFW", "color": "coral", "at": 1, "s": .26},
                {"x": -2.9, "y": -1.6, "text": "PHYSICAL ACLs", "color": "gold", "at": 1, "s": .24},
                {"x": 4.3, "y": 1.55, "text": "OUTSIDE EVERY GATE", "color": "coral", "at": 2, "s": .22}]},
      badge="PATHS NO GATE SEES", warn=True, bullets=[], q=[[3, 1100, 470]], close=[0],
      kw=["outside every VPC control", "!no distributed firewall", "keep servers off", "!go-live"], lines=[
  "Two, outside every V P C control.",
  "VLAN-extended subnets: bare metal hosts share the broadcast domain with no distributed firewall. Write physical A C Ls, and give the extension an end date.",
  "And the external transit VLAN: keep servers off it.",
  "So what do you check before go-live?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["Licence + E-W rules", "Justify each Public", "Pick a policy", "DTGW: private to VNA", "Logged catch-all"],
      "top": 2.55, "gap": .98, "cz": 9.8},
      badge="FIVE CHECKS", warn=True, bullets=[], q=[[6, 1150, 420]], close=[0],
      kw=["Five checks", "east-west rules", "every public subnet", "chosen", "private traffic", "!leave quietly", "!the order"], lines=[
  "Five checks.",
  "Licence on, and default east-west rules on in every V P C.",
  "A reason for every public subnet.",
  "Connectivity policies chosen, not left at community.",
  "On a distributed transit gateway: only private traffic reaches the V N A.",
  "And a logged catch-all, because defaults let what you missed leave quietly.",
  "Now look back. Notice the order?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Route exists?", "Which VPCs talk?", "Edge guard rail", "DFW: every path"]},
      badge="THE FOUR GATES", bullets=[], close=[0], kw=["outside in", "route", "may talk", "guard rail", "every path"], lines=[
  "We walked a packet from the outside in.",
  "Gate one: does a route exist?",
  "Gate two: which V P Cs may talk?",
  "Gate three: a coarse guard rail at the edge, in practice on a centralized gateway.",
  "Gate four: the distributed firewall, on every path.",
 ]),
 dict(id="end1", visual="vpcgates", params={**G, "flows": [{"path": IN_WEB, "color": "teal", "at": 0}, {"path": APP_VNA, "color": "teal", "at": 0}],
      "hl": {"web": 1}, "gates": [g1(0), g2(0), g3(0)] + g4(0, color="teal"),
      "marks": [{"x": -4.75, "y": -0.5, "text": "DFW DECIDES", "color": "teal", "at": 1, "s": .24}]},
      badge="THE TAKEAWAY", bullets=[], close=[1], kw=["public subnets", "possible", "comments"], lines=[
  "So, does your V P C firewall see your public subnets?",
  "On a distributed transit gateway, only the distributed firewall does. Routing decides what is possible; policy decides what is allowed.",
  "Which gate does your design lean on most? Tell me in the comments.",
 ]),
]

BLOG = {"title": "THE FOUR GATES", "subtitle": "VMware NSX VPC traffic in VCF 9.1",
        "before": "DISTRIBUTED TGW: public traffic never reaches the VNA", "after": "GATE 4: the DFW on every VM decides",
        "before_scene": "dtgw1", "after_scene": "dfw1",
        "credit": "Based on: VCF 9.1 VPC Networking blog series, Parts 5 and 6, VMware"}

CREDIT = CREDIT_TXT
CREDIT_SCENES = ["hook1", "gate1", "gate2", "gate3", "dtgw1", "dfw1", "flows1", "flows2", "gaps1", "end1"]

HOOK = {"tag": "VCF 9.1 · NSX VPC", "line1": "YOUR VPC FIREWALL MAY", "line2": "NOT SEE PUBLIC SUBNETS", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.replace("V P C", "VPC").split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
