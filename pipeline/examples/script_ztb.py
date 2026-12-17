# "One hacked camera. Can it reach every laptop in your branch?": Zscaler Zero Trust Branch agentless device segmentation
# ("network of one", /32 per device), as a Zero Trust design scenario.
# Sources: Zscaler blog "Zero Trust Inside: Device Segmentation for Branch, Factory and Campus" (Nov 11, 2024);
# Zscaler data sheet "Zero Trust Device Segmentation"; Zscaler deck "Zero Trust Branch: An Architectural Deep Dive" (2025);
# Zscaler blogs "Zero Trust Branch: Redefining Connectivity" (Jan 28, 2026), "Zero Trust Branch Is Now Available in FedRAMP
# Moderate and High" (Aug 2, 2026), "CISA's Agentic AI Alert: Why Your Branch Networks Need Zero Trust Now" (Dec 3, 2026);
# CISA "Microsegmentation in Zero Trust Part One: Introduction and Planning" (Jul 2025).
# Open-loop structure: hook question -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the "ztb" visual (cx 0): x -6..6, y -2.4..3.0

ZONES = [{"x": -2.0, "y": -0.45, "w": 8.0, "h": 3.1, "color": "teal", "label": "BRANCH VLAN"},
         {"x": 4.0, "y": -1.45, "w": 3.6, "h": 1.05, "color": "coral", "label": "ZSCALER CLOUD"}]
NODES = [
 {"id": "cam", "label": "IP CAMERA", "kind": "dev", "x": -4.6, "y": -1.4},
 {"id": "lap", "label": "LAPTOP", "kind": "dev", "x": -2.0, "y": -1.4},
 {"id": "prn", "label": "PRINTER", "kind": "dev", "x": 0.6, "y": -1.4},
 {"id": "csw", "label": "CORE SWITCH", "kind": "csw", "x": -2.0, "y": 0.55},
 {"id": "gw", "label": "ZTB GATEWAY", "kind": "ztgw", "x": 4.0, "y": 0.55},
 {"id": "zte", "label": "ZT EXCHANGE", "kind": "sse", "x": 4.0, "y": -1.5},
]
LINKS = [["cam", "csw"], ["lap", "csw"], ["prn", "csw"], ["csw", "gw"], ["gw", "zte", "tunnel"]]
Z = {"zones": ZONES, "nodes": NODES, "links": LINKS}
# hairpin waypoints: device -> switch -> gateway -> back to switch -> peer
UP, DN = [1.0, 0.85], [1.0, 0.25]
FLAT = [{"path": ["cam", "csw", "lap"], "color": "coral", "at": 0}, {"path": ["cam", [-3.3, 0.1], "csw", "prn"], "color": "coral", "at": 0}]
M32 = lambda at: [{"x": -4.6, "y": -0.75, "text": "/32", "color": "gold", "at": at}, {"x": -2.0, "y": -0.75, "text": "/32", "color": "gold", "at": at},
                  {"x": 0.6, "y": -0.75, "text": "/32", "color": "gold", "at": at}]

SCENES = [
 dict(id="hook1", visual="ztb", params={**Z, "flows": FLAT, "hl": {"cam": 0}, "marks": [{"x": -4.6, "y": -0.72, "text": "COMPROMISED", "color": "coral", "at": 0}],
      "tags": [["FLAT VLAN: ANY DEVICE REACHES ANY DEVICE", "coral"]]},
      badge=None, bullets=[], q=[[2, 640, 470]], mech=[1, "NETWORK OF ONE", 2.5],
      kw=["!hacked camera", "network of one", "!One device per network", "/32", "!stop an attacker"], lines=[
  "One hacked camera. Can it reach every laptop in your branch?",
  "On a flat VLAN, yes. Zscaler's answer has a name: a network of one.",
  "Wait, a network of one? One device per network?",
  "Exactly. Every device gets a slash thirty two, so no two devices share a subnet.",
  "But how would a subnet mask stop an attacker?",
 ]),
 dict(id="flat1", visual="ztb", params={**Z, "flows": FLAT, "hl": {"cam": 1, "lap": 1, "prn": 1}, "tags": [["SAME VLAN: SWITCHED, NOT FILTERED", "coral"]]},
      badge="THE FLAT BRANCH", warn=True, bullets=[(1, "Compromised endpoint scans"), (2, "Coarse zones: VLAN / IP"), (3, "East-west stays on switch")],
      q=[[4, 640, 470]], close=[0], kw=["problem", "scan", "coarse zones", "same VLAN", "!subnet mask"], lines=[
  "Start with the problem C I S A describes.",
  "In a flat network, a compromised endpoint can scan for, and reach, other systems directly.",
  "Traditional segmentation draws coarse zones by VLAN or I P range, enforced with static firewall rules.",
  "But camera and laptop share a VLAN, and Zscaler says older A C L and firewall setups handle that traffic poorly.",
  "So how does a subnet mask change any of this?",
 ]),
 dict(id="mask1", visual="ztb", params={**Z, "flows": [{"path": ["lap", "csw", UP, "gw", DN, "csw", "prn"], "color": "teal", "at": 2}],
      "hl": {"lap": 1, "gw": 3}, "marks": M32(1), "tags": [["EVERY PEER IS OFF-SUBNET", "gold"]]},
      badge="WHY /32 WORKS", bullets=[(1, "Only address in its subnet"), (2, "Peer = off-subnet"), (3, "Next hop: default gateway")],
      q=[[4, 640, 470]], close=[0], kw=["where to send", "only address", "off-subnet", "next hop", "!who is that gateway"], lines=[
  "Because of how a host decides where to send a packet.",
  "With a slash thirty two mask, a device sees itself as the only address in its subnet.",
  "So every destination, even the printer one switch port away, is off-subnet.",
  "Zscaler's design deck puts it simply: the default gateway becomes the next hop, even for peers on the same VLAN.",
  "So who is that gateway?",
 ]),
 dict(id="gw1", visual="ztb", params={**Z, "flows": [{"path": ["csw", "gw"], "color": "gold", "at": 1, "tunnel": True}],
      "hl": {"gw": 0, "csw": 2}, "marks": [{"x": -2.0, "y": 1.2, "text": "SVI OFF", "color": "coral", "at": 2}, {"x": 1.0, "y": 0.95, "text": "TRUNK", "color": "gold", "at": 1}],
      "tags": [["APPLIANCE = DEFAULT GATEWAY", "gold"]]},
      badge="STEP 1: TAKE THE GATEWAY", bullets=[(1, "Next to core switch, trunk"), (2, "VLAN SVI shut down"), (3, "Active / standby pair")],
      q=[[4, 640, 470]], close=[0], kw=["branch appliance", "trunk port", "SVI", "active-standby", "!slash thirty two"], lines=[
  "The branch appliance.",
  "Zscaler places it next to the core switch, on a trunk port.",
  "The switch's S V I for that VLAN is turned off, and the appliance becomes the default gateway.",
  "Usually there are two of them, as an active-standby pair.",
  "But devices already have addresses. How does each one end up with a slash thirty two?",
 ]),
 dict(id="dhcp1", visual="ztb", params={**Z, "flows": [{"path": ["gw", DN, "csw", "cam"], "color": "gold", "at": 1}, {"path": ["gw", DN, "csw", "lap"], "color": "gold", "at": 1},
      {"path": ["gw", DN, "csw", "prn"], "color": "gold", "at": 1}], "hl": {"gw": 1}, "marks": M32(1), "tags": [["DHCP RENEWAL: MASK BECOMES /32", "gold"]]},
      badge="STEP 2: SHRINK THE MASK", bullets=[(1, "Lease renewal: /32"), (2, "Or DHCP option 1"), (3, "Static: scripts")],
      q=[[4, 640, 470]], close=[0], kw=["DHCP", "renews", "option 1", "without downtime", "!what decides"], lines=[
  "Through D H C P.",
  "When a device renews its lease, the appliance, acting as a D H C P proxy, changes its netmask to slash thirty two.",
  "Your own D H C P server or relay can also hand it out, with option one, the subnet mask.",
  "For static devices, Zscaler provides scripts that change the netmask without downtime.",
  "Now every packet crosses the gateway. So what decides which ones get through?",
 ]),
 dict(id="policy1", visual="ztb", params={**Z, "flows": [{"path": ["cam", "csw", UP, "gw"], "color": "coral", "at": 1}, {"path": ["lap", "csw", UP, "gw", DN, "csw", "prn"], "color": "teal", "at": 2}],
      "hl": {"gw": 0}, "marks": [{"x": 2.4, "y": 1.25, "text": "CAMERA > PRINTER: BLOCKED", "color": "coral", "at": 2}],
      "tags": [["POLICY PER DEVICE TYPE", "teal"]]},
      badge="STEP 3: DECIDE", bullets=[(1, "Discover + classify"), (2, "Rules by device type"), (3, "No agents")],
      q=[[4, 640, 470]], close=[0], kw=["Policy", "classifies", "cameras", "agents", "!nobody has classified"], lines=[
  "Policy, built from what the appliance discovers.",
  "It classifies devices by type, operating system or custom attributes, and keeps the groups current.",
  "Rules limit traffic between device types. Zscaler's examples: block cameras from printers, and block internal R D P.",
  "And no agents. C I S A notes legacy, I o T and O T devices often can't run one.",
  "But what about a device nobody has classified yet?",
 ]),
 dict(id="see1", visual="ztb", params={**Z, "flows": [{"path": ["cam", "csw", UP, "gw"], "color": "coral", "at": 2}, {"path": ["lap", "csw", UP, "gw", "zte"], "color": "teal", "at": 2}],
      "hl": {"gw": 1}, "down": {"prn": 0}, "downLabel": "ISOLATED", "tags": [["EVERY FLOW ON ONE MAP", "teal"]]},
      badge="UNKNOWN DEVICES", bullets=[(0, "Unknown MACs isolated"), (1, "North-south + east-west"), (2, "Red blocked, green allowed")],
      q=[[3, 640, 470]], close=[0], kw=["isolated", "see them", "red", "!goes wrong"], lines=[
  "The data sheet says unknown MAC addresses can be isolated automatically.",
  "And because every flow crosses the gateway, you can see them: north-south and east-west, on one map.",
  "Blocked flows show red, allowed green, and you can search by MAC, hostname or I P.",
  "So what do you do when something goes wrong?",
 ]),
 dict(id="kill1", visual="checklist", params={"items": ["GREEN", "YELLOW", "ORANGE", "RED"]},
      badge="RANSOMWARE KILL SWITCH", warn=True, bullets=[],
      q=[[3, 1150, 420]], close=[0], kw=["kill switch", "API call", "severity levels", "!leaves it"], lines=[
  "You pull a ransomware kill switch.",
  "One click, or an A P I call, blocks risky ports and protocols, and can cut off whole network zones.",
  "It comes with preset severity levels: green, yellow, orange and red.",
  "So the branch can tighten itself. But what about traffic that leaves it?",
 ]),
 dict(id="out1", visual="ztb", params={**Z, "flows": [{"path": ["lap", "csw", UP, "gw", "zte"], "color": "blue", "at": 1, "tunnel": True}],
      "hl": {"gw": 1, "zte": 2}, "marks": [{"x": 5.0, "y": -0.45, "text": "OUTBOUND TLS", "color": "blue", "at": 1}], "tags": [["NO INBOUND PORTS · NO ROUTABLE OVERLAY", "blue"]]},
      badge="LEAVING THE BRANCH", bullets=[(2, "ZIA: internet + SaaS"), (2, "ZPA: private apps"), (4, "Gateway or one-arm")],
      q=[[5, 640, 470]], close=[0], kw=["outbound", "TLS", "ZIA", "no routable overlay", "one-arm", "!Not quite"], lines=[
  "It goes outbound only.",
  "The appliance reaches the Zero Trust Exchange over an outbound T L S connection, steered by a built-in D N S proxy.",
  "Internet and SaaS go through Z I A, private apps through Z P A, and a built-in App Connector serves apps hosted at the branch.",
  "Zscaler says there's no routable overlay and no inbound service exposed to the internet.",
  "It can run as the gateway itself, or one-arm next to an existing SD-WAN edge.",
  "So can you switch this on everywhere tomorrow? Not quite.",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["Map dependencies", "Log, then enforce", "List static IPs", "Plan lease timing"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]], close=[0],
      kw=["four checks", "needs", "permissive mode", "static devices", "renew", "!the pattern"], lines=[
  "There are four checks first.",
  "One: map what each device needs to do its job, as C I S A advises.",
  "Two: start in a permissive mode that logs violations, then enforce.",
  "Three: list your static devices. They need the netmask change, by script or by hand.",
  "Four: D H C P devices get the slash thirty two at renewal, so plan for lease timing, and check Zscaler's docs.",
  "Now step back. Did you notice the pattern?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Shrink to /32", "Gateway = next hop", "Policy per device", "Kill switch ready"]},
      badge="THE WHOLE PATH", bullets=[], close=[0], kw=["out of the switch", "network of one", "next hop", "policy", "enforcement points"], lines=[
  "Every step moved the decision out of the switch.",
  "Shrink each device to a network of one.",
  "Make the gateway every packet's next hop.",
  "Decide per device type, with policy you can see, and keep a kill switch for the bad day.",
  "C I S A calls these policy enforcement points: the places where access is granted or denied.",
 ]),
 dict(id="end1", visual="ztb", params={**Z, "flows": [{"path": ["cam", "csw", UP, "gw"], "color": "coral", "at": 0}, {"path": ["lap", "csw", UP, "gw", "zte"], "color": "teal", "at": 0}],
      "hl": {"gw": 0}, "marks": M32(0) + [{"x": 2.4, "y": 1.25, "text": "BLOCKED", "color": "coral", "at": 0}], "tags": [["EVERY DEVICE: A NETWORK OF ONE", "teal"]]},
      badge="THE TAKEAWAY", bullets=[], kw=["hacked camera", "network of one", "flat VLAN"], close=[1], lines=[
  "So, can one hacked camera reach every laptop in your branch?",
  "Not when every device is a network of one, and the gateway decides.",
  "Which device on your flat VLAN worries you most? Tell me in the comments.",
 ]),
]

BLOG = {"title": "A NETWORK OF ONE", "subtitle": "Branch device segmentation with /32 per device",
        "before": "FLAT VLAN: any device reaches any device", "after": "/32: every flow crosses the gateway",
        "before_scene": "flat1", "after_scene": "policy1",
        "credit": "Based on: Zero Trust Branch device segmentation docs and blogs, Zscaler"}

CREDIT = "Based on: Zero Trust Device Segmentation (blog, data sheet, Zero Trust Branch deep dive), Zscaler"
CREDIT_SCENES = ["hook1", "flat1", "mask1", "gw1", "dhcp1", "policy1", "see1", "out1", "end1"]

HOOK = {"tag": "ZERO TRUST · BRANCH", "line1": "ONE HACKED CAMERA", "line2": "EVERY LAPTOP EXPOSED?", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
