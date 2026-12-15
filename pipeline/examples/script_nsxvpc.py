# "Move VLAN workloads into VPCs without renumbering": VCF 9.1 NSX VPC VLAN extension, as a VMware NSX / VCF design scenario.
# Sources: VMware Cloud Foundation Blog "VCF 9.1 VPC Networking, Part 4: VLAN Extension Under the Hood" (S. Qamar, A. Pillai, Dec 3, 2026:
# four objects, Layer 2 vs Layer 2 + Layer 3, firewall for both exits, migration steps, half-moved apps, 1:1:1 scaling, DHCP, error 640524,
# DTGW move order, plan the removal); "VCF 9.1 VPC Networking, Part 3: The Distributed Transit Gateway" (Nov 22, 2026: DTGW on every ESX host,
# no Edge, no routing protocol, VPC Gateway -> DTGW -> uplink, router sees VPC addresses as directly connected, ARP, DTGW answers).
# Open-loop structure (house style since 2026-12-10): hook question -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the "nsxvpc" visual (cx 0): x -6..6, y -2.4..3.0

def ZL(): return {"x": -3.6, "y": -0.55, "w": 4.4, "h": 2.7, "color": "blue", "label": "DVPG · VLAN 121", "fill": .14}
def ZR(): return {"x": 3.1, "y": -0.55, "w": 5.2, "h": 2.7, "color": "teal", "label": "VPC SUBNET · VLAN EXT", "fill": .16}
PGW = {"id": "pgw", "label": "PHYSICAL GW", "kind": "pgw", "x": -3.6, "y": 2.15}
DLC = {"id": "dlc", "label": "DLC · VLAN 121", "kind": "dlc", "x": -0.3, "y": 2.15}
WEB = {"id": "web", "label": "VM ON VLAN", "kind": "dvm", "x": -3.6, "y": 0.0}
DB = {"id": "db", "label": "VM ON VLAN", "kind": "dvm", "x": -3.6, "y": -1.2}
APP = {"id": "app", "label": "MOVED VM", "kind": "ovm", "x": 1.85, "y": -1.0}
VGW = {"id": "vgw", "label": "VPC GATEWAY", "kind": "vpcgw", "x": 4.25, "y": 0.15}
DTGW = {"id": "dtgw", "label": "TRANSIT GW", "kind": "dtgw", "x": 2.0, "y": 1.62}
L2N = [PGW, DLC, WEB, DB, APP]
L2L = [["pgw", "dlc"], ["pgw", "web"], ["pgw", "db"], ["dlc", "app"]]
L3N = L2N + [VGW, DTGW]
L3L = L2L + [["dlc", "dtgw"], ["app", "vgw"], ["vgw", "dtgw"]]
def L2(**kw): return {"zones": [ZL(), ZR()], "nodes": L2N, "links": L2L, **kw}
def L3(**kw): return {"zones": [ZL(), ZR()], "nodes": L3N, "links": L3L, **kw}

F_BRIDGE = {"path": ["db", [-1.0, -1.25], "app"], "color": "teal", "at": 0}
F_L2GW = {"path": ["app", [0.4, 0.4], "dlc", "pgw"], "color": "gold", "at": 0}
F_VLANGW = {"path": ["web", [-4.5, 1.1], "pgw"], "color": "gold", "at": 0}
F_L3GW = {"path": ["app", [3.1, -0.4], "vgw", "dtgw"], "color": "teal", "at": 0}

# routed default (Part 3): VM -> VPC Gateway -> DTGW -> uplink on the external VLAN -> physical gateway
RT_ZONE = {"x": 3.1, "y": -0.45, "w": 5.2, "h": 2.9, "color": "teal", "label": "VPC · PUBLIC SUBNET", "fill": .16}
RT_EXT = {"x": -2.0, "y": 2.15, "w": 6.6, "h": 1.1, "color": "gold", "label": "EXTERNAL VLAN", "fill": .1, "ly": -1.65}
RT_N = [{"id": "pgw", "label": "PHYSICAL GW", "kind": "pgw", "x": -3.6, "y": 2.15},
        {"id": "dtgw", "label": "TRANSIT GW", "kind": "dtgw", "x": -0.2, "y": 2.15},
        {"id": "vgw", "label": "VPC GATEWAY", "kind": "vpcgw", "x": 3.1, "y": 0.35},
        {"id": "vm", "label": "VM", "kind": "ovm", "x": 3.1, "y": -1.1}]
RT_L = [["pgw", "dtgw"], ["dtgw", "vgw"], ["vgw", "vm"]]

SCENES = [
 dict(id="hook1", visual="nsxvpc", params=L2(flows=[F_BRIDGE, F_L2GW], hl={"app": 0, "dlc": 0}, tags=[["SAME IP · SAME GATEWAY", "teal"]]),
      badge=None, bullets=[], q=[[2, 640, 560]], mech=[1, "VLAN EXTENSION", 2.5], kw=["renumbering", "VLAN extension", "!old VLAN", "out of the plan", "normally"], lines=[
  "How do you move VLAN workloads into V P Cs without renumbering one I P?",
  "In V C F nine point one, the answer is VLAN extension.",
  "Wait. A V P C subnet that is also your old VLAN?",
  "Exactly. VMware says renumbering stalls most migrations. This takes it out of the plan.",
  "But first, how does a V P C normally reach the physical network?",
 ]),
 dict(id="why1", visual="nsxvpc", params={"zones": [RT_EXT, RT_ZONE], "nodes": RT_N, "links": RT_L, "hl": {"dtgw": 0, "vm": 1},
      "flows": [{"path": ["vm", "vgw", [1.6, 1.2], "dtgw", "pgw"], "color": "teal", "at": 1}, {"path": ["pgw", [-1.9, 2.75], "dtgw"], "color": "gold", "at": 2}],
      "tags": [["NO EDGE · NO BGP", "teal"]]},
      badge="THE ROUTED DEFAULT", bullets=[(0, "DTGW on every host"), (0, "No Edge, no routing"), (2, "Router: directly connected")],
      q=[[3, 640, 560]], kw=["every ESX host", "VPC Gateway", "directly connected", "!already run"], close=[0], lines=[
  "Through a Distributed Transit Gateway, which N S X builds on every E S X host. No Edge, no routing protocol.",
  "A V M's packet goes to its V P C Gateway, then the transit gateway, then out the host uplink.",
  "Coming back, the router sees the address as directly connected, and the transit gateway answers its A R P.",
  "That routed model gives every new app a new overlay subnet. So what about the VLANs you already run?",
 ]),
 dict(id="objs1", visual="checklist", params={"items": ["Reserved IP block", "Dedicated DLC", "DTGW attach (L3)", "VPC subnet: VLAN ext"]},
      badge="FOUR OBJECTS", bullets=[], q=[[5, 1150, 420]], kw=["four objects", "exact CIDR", "dedicated", "only for Layer 3", "VLAN Extension", "!each mode"], close=[0], lines=[
  "You extend them, with four objects.",
  "One: a reserved I P block with the VLAN's exact C I D R, reserved for one specific subnet.",
  "Two: a dedicated Distributed VLAN Connection, or D L C, holding the VLAN I D, the gateway, and the mode.",
  "Three, only for layer three: that D L C attached to the transit gateway.",
  "Four: a V P C subnet with VLAN Extension on, using that D L C.",
  "So what does each mode change?",
 ]),
 dict(id="l2mode", visual="nsxvpc", params=L2(flows=[{**F_L2GW, "at": 1}, {**F_VLANGW, "at": 1}], hl={"pgw": 1, "dlc": 0}, tags=[["EXIT: PHYSICAL GATEWAY", "gold"]]),
      badge="MODE 1: LAYER 2", bullets=[(0, "DLC not on the DTGW"), (1, "Gateway: physical"), (2, "No exit via the VPC")],
      q=[[3, 640, 560]], kw=["Layer 2 mode", "physical gateway", "!can't leave", "!other VPCs"], close=[0], lines=[
  "Layer two mode first. The D L C is not attached to the transit gateway.",
  "Moved V Ms and V Ms still on the VLAN both route through the VLAN's physical gateway.",
  "So overlay traffic can't leave through the V P C at all.",
  "But what if the moved V Ms need other V P Cs and V P C services?",
 ]),
 dict(id="l3mode", visual="nsxvpc", params=L3(flows=[{**F_L3GW, "at": 2}, {**F_VLANGW, "at": 3}], hl={"dtgw": 1, "vgw": 2, "pgw": 3}, tags=[["DLC ATTACHED TO DTGW", "teal"]]),
      badge="MODE 2: LAYER 2 + LAYER 3", bullets=[(1, "DLC on the DTGW"), (2, "Moved VMs: VPC GW"), (3, "VLAN VMs: phys. GW")],
      q=[[4, 640, 560]], kw=["Layer 2 + Layer 3", "Connectivity", "VPC Gateway", "physical gateway", "!two gateways"], close=[0], lines=[
  "Then you pick layer two plus layer three.",
  "The D L C is attached to the transit gateway, and a V P C Gateway Connectivity toggle appears on the subnet.",
  "Now moved V Ms route through the V P C Gateway, and can reach outside through the V P C.",
  "V Ms still on the VLAN keep using the physical gateway.",
  "One subnet, two gateways. So what happens to rules written for only one?",
 ]),
 dict(id="fw1", visual="nsxvpc", params=L3(flows=[{**F_L3GW, "color": "coral", "at": 1}, {**F_VLANGW, "color": "coral", "at": 1}], hl={"dtgw": 1, "pgw": 1}, tags=[["POLICY FOR BOTH EXITS", "coral"]]),
      badge="TWO EXITS", warn=True, bullets=[(2, "Distributed firewall"), (2, "Gateway firewall"), (2, "Physical ACLs")],
      q=[[3, 640, 560]], kw=["firewall policy", "two routing exits", "both paths", "!actually move"], close=[0], lines=[
  "They miss the other exit. So this mode is a firewall policy question.",
  "In this mode the subnet has two routing exits.",
  "The distributed firewall, the gateway firewall, and any physical A C Ls must be written for both paths.",
  "With both paths covered, how do you actually move the V Ms?",
 ]),
 dict(id="steps1", visual="checklist", params={"items": ["Block = VLAN CIDR", "Dedicated DLC", "L3: attach to DTGW", "Subnet: VLAN ext on", "Move VMs 1 by 1"], "top": 2.55, "gap": .98, "cz": 9.8},
      badge="THE MOVE, IN ORDER", bullets=[], q=[[6, 1150, 420]], kw=["five steps", "reserved block", "dedicated DLC", "transit gateway", "VLAN Extension", "one at a time", "!half moved"], close=[0], lines=[
  "In five steps, in this order.",
  "Create the reserved block with the VLAN's C I D R.",
  "Create the dedicated D L C, with the gateway and the mode.",
  "For layer three, attach it to the transit gateway.",
  "Create the V P C subnet with VLAN Extension on.",
  "Then in v Sphere, move V Ms to the new subnet one at a time. Same I P, mask and gateway.",
  "So what happens to an app that's only half moved?",
 ]),
 dict(id="half1", visual="nsxvpc", params=L2(flows=[{**F_BRIDGE, "at": 1}], hl={"db": 1, "app": 1, "pgw": 3}, tags=[["ONE BROADCAST DOMAIN", "teal"]]),
      badge="HALF MOVED", bullets=[(1, "One broadcast domain"), (2, "Last VM: retire DVPG"), (3, "VLAN stays if needed")],
      q=[[4, 640, 560]], kw=["keeps working", "one broadcast domain", "retire the port group", "physical hosts", "!every VLAN"], close=[0], lines=[
  "It keeps working.",
  "Both halves share one broadcast domain, so V Ms on the port group still reach V Ms already in the V P C subnet.",
  "When the last V M moves, you can retire the port group.",
  "But the VLAN stays, for any physical hosts or appliances that still need it.",
  "So why not extend every VLAN and stop there?",
 ]),
 dict(id="scale1", visual="loop", params={"items": ["1 VLAN", "1 DLC", "1 SUBNET"]},
      badge="WHY NOT EVERY VLAN", bullets=[], q=[[4, 640, 330]], kw=["doesn't scale", "one-for-one", "tracks exits", "only while you migrate", "!check"], close=[0], lines=[
  "Because it doesn't scale like the routed model.",
  "VLAN extension is strictly one-for-one: one VLAN, one dedicated D L C, one V P C subnet.",
  "In the routed model, one shared D L C serves every V P C, so VLAN count tracks exits, not subnets.",
  "VMware's rule: build new workloads routed, and extend a VLAN only while you migrate it, or when it truly needs layer two adjacency.",
  "So before you extend the first one, what should you check?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["No DHCP on subnet", "1 block = 1 subnet", "Attach DLC first"]},
      badge="THREE CHECKS", warn=True, bullets=[], q=[[4, 1150, 420]], kw=["Three checks", "DHCP", "exactly one subnet", "destination first", "!in common"], close=[0], lines=[
  "Three checks, from the VMware post.",
  "One: D H C P is not available on a VLAN-extended subnet.",
  "Two: one reserved block serves exactly one subnet. A second one failed in their lab with error six four oh five two four.",
  "Three: to move a V P C to another transit gateway, attach the D L C to the destination first, then detach it from the source.",
  "Now step back. What did every step have in common?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Block = VLAN CIDR", "DLC sets the mode", "Subnet extends VLAN", "Move, then retire"]},
      badge="THE WHOLE PATH", bullets=[], kw=["Nothing inside the VM", "VLAN's CIDR", "sets the mode", "extends the VLAN", "retire the port group"], close=[0], lines=[
  "Nothing inside the V M changed. Only the network it's attached to.",
  "One: a reserved block with the VLAN's C I D R.",
  "Two: a D L C that sets the mode.",
  "Three: a subnet that extends the VLAN.",
  "Four: move the V Ms, then retire the port group.",
 ]),
 dict(id="end1", visual="nsxvpc", params=L3(flows=[F_BRIDGE, F_L3GW], hl={"app": 0, "dlc": 0}, tags=[["IPs CHANGED: 0", "teal"]]),
      badge="THE TAKEAWAY", bullets=[(1, "Extend, move, then remove")], kw=["without renumbering", "Extend the VLAN", "first"], close=[1], lines=[
  "So, how do you move VLAN workloads into V P Cs without renumbering one I P?",
  "Extend the VLAN, move the V Ms, and plan the day you remove the extension.",
  "Which VLAN would you extend first? Tell me in the comments.",
 ]),
]

BLOG = {"title": "NSX VLAN EXTENSION", "subtitle": "Into VCF 9.1 VPCs without renumbering",
        "before": "LAYER 2: every VM exits via the physical gateway", "after": "LAYER 2 + 3: moved VMs route via the VPC Gateway",
        "before_scene": "l2mode", "after_scene": "l3mode",
        "credit": "Based on: VCF 9.1 VPC Networking blog series, Parts 3 and 4, VMware"}

CREDIT = "Based on: VCF 9.1 VPC Networking blog series, Parts 3 and 4, VMware"
CREDIT_SCENES = ["hook1", "why1", "l2mode", "l3mode", "fw1", "half1", "end1"]

HOOK = {"tag": "VCF 9.1 · NSX VPC", "line1": "MOVE VLANS INTO VPCs", "line2": "WITHOUT RENUMBERING", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
