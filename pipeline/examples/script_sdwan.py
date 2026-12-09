# "Lose the controllers, branches get 12 hours": Cisco Catalyst SD-WAN 26.2 - SD-WAN IKEv2 keying and the resilient data plane. ~5 min.
# Sources: Cisco Catalyst SD-WAN Release Notes 26.2.x; Security Configuration Guide 26.x "SD-WAN IKEv2 and Post-Quantum Encryption";
# High Availability Configuration Guide 26.x "Resilient data plane" (overview, configure, verify, feature history; updated Oct 14, 2026);
# Security Configuration Guide 26.x "Configure Security Parameters"; Cisco Catalyst SD-WAN Design Guide (CVD).
# Layout for the "sdwan" visual: x -6..6, y -2.4..3.0

ZONES = [{"x": -1.4, "y": 2.3, "w": 8.9, "h": 1.1, "color": "gold", "label": ""},
         {"x": -4.4, "y": -0.6, "w": 3.0, "h": 3.4, "color": "blue", "label": "BRANCHES"},
         {"x": 4.3, "y": -0.6, "w": 3.0, "h": 3.4, "color": "teal", "label": "DATA CENTER"}]
NODES = [
 {"id": "mgr", "label": "MANAGER", "kind": "ctrl", "x": -4.4, "y": 2.3},
 {"id": "ctl", "label": "CONTROLLER", "kind": "ctrl", "x": -1.4, "y": 2.3},
 {"id": "val", "label": "VALIDATOR", "kind": "ctrl", "x": 1.6, "y": 2.3},
 {"id": "b1", "label": "BRANCH 1", "kind": "wedge", "x": -4.4, "y": 0.5},
 {"id": "b2", "label": "BRANCH 2", "kind": "wedge", "x": -4.4, "y": -0.6},
 {"id": "b3", "label": "BRANCH 3", "kind": "wedge", "x": -4.4, "y": -1.7},
 {"id": "wan", "label": "WAN TRANSPORT", "kind": "wan", "x": 0.0, "y": -0.6},
 {"id": "hub", "label": "DC HUB", "kind": "dchub", "x": 4.3, "y": 0.1},
 {"id": "app", "label": "DC APPS", "kind": "apps", "x": 4.3, "y": -1.3},
]
LINKS = [["b1", "ctl", "ctrl"], ["b2", "ctl", "ctrl"], ["b3", "ctl", "ctrl"], ["hub", "ctl", "ctrl"],
         ["b1", "wan", "tunnel"], ["b2", "wan", "tunnel"], ["b3", "wan", "tunnel"], ["wan", "hub", "tunnel"], ["hub", "app"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}
DOWN0 = {"mgr": 0, "ctl": 0, "val": 0}

OVER1 = ["b1", "wan", "hub", "app"]
OVER2 = ["b3", "wan", "hub", "app"]
KEYS = ["b1", "ctl", "b2"]
RES1 = ["b1", [-1.6, 1.0], [1.6, 0.9], "hub"]          # resilient IKEv2/IPsec tunnel, drawn as its own curved path
RES1A = RES1 + ["app"]

SCENES = [
 dict(id="hook1", visual="sdwan", params={**G, "down": DOWN0, "flows": [{"path": OVER1, "color": "coral", "at": 0}, {"path": OVER2, "color": "gold", "at": 0}],
      "hl": {"b1": 0, "b3": 0}}, badge=None, bullets=[], lines=[
  "Lose your S D-WAN controllers, and your branches start a clock.",
  "By default, Cisco's design guide says edges keep their last routes, policies and keys for up to twelve hours.",
  "Release twenty six point two adds two ways to outlast that. Here's how they work, and where they stop.",
 ]),
 dict(id="keys1", visual="sdwan", params={**G, "flows": [{"path": KEYS, "color": "gold", "at": 1}, {"path": OVER1, "color": "teal", "at": 0}],
      "hl": {"ctl": 2}}, badge="WHERE THE KEYS COME FROM", bullets=[(1, "Router to controller"), (2, "Controller to peers"), (3, "Key per TLOC, in OMP")], lines=[
  "First, why controllers matter to the data plane.",
  "Each router generates a new A E S key for its data path, and sends it to the controllers over D T L S or T L S.",
  "The controllers pass it to the peer routers.",
  "The design guide describes one key per T LOC, carried in O M P, with a twenty-four hour lifetime.",
 ]),
 dict(id="out1", visual="sdwan", params={**G, "down": {"mgr": 1, "ctl": 1, "val": 1}, "flows": [{"path": OVER1, "color": "coral", "at": 0}],
      "hl": {"b1": 2}}, badge="CONTROLLERS DOWN", warn=True, bullets=[(1, "Last state: up to 12 h"), (2, "Keys via controllers"), (3, "Cold boot, no controllers")], lines=[
  "Now take the controllers away.",
  "Edges keep forwarding on their last known state for the O M P graceful restart timer: twelve hours by default.",
  "But in the default model, new keys still travel through the controllers.",
  "And Cisco calls out a harder case: a branch that boots with no controller at all.",
 ]),
 dict(id="ike1", visual="sdwan", params={**G, "down": DOWN0, "flows": [{"path": OVER1, "color": "teal", "at": 1}, {"path": ["b2", "wan", "hub"], "color": "gold", "at": 2}],
      "hl": {"b1": 1, "hub": 1}}, badge="FIX 1: IKEV2 KEYING", bullets=[(1, "Keys: router to router"), (2, "Rekey w/o controllers"), (3, "Dynamic pre-shared key")], lines=[
  "Fix one: S D-WAN I K E version two, new in twenty six point two point one.",
  "Routers establish and refresh I P sec data plane keys directly with each other, instead of relying on the controllers.",
  "If they lose the controllers after learning routing and peer information, they can keep refreshing keys.",
  "Peers authenticate with a dynamic pre-shared key.",
 ]),
 dict(id="pqc1", visual="checklist", params={"items": ["ML-KEM-768 default", "ML-KEM-1024 option", "PPK: dynamic or manual", "Control plane: TLS 1.3"], "top": 2.55, "gap": 1.08, "cz": 9.6},
      badge="POST-QUANTUM OPTIONS", bullets=[], lines=[
  "It also carries the post-quantum options.",
  "One: P Q C, with M L KEM seven sixty eight as the default.",
  "Two: M L KEM ten twenty four instead, and you either allow classical fallback or require P Q C.",
  "Three: post-quantum pre-shared keys, dynamic from an external key source, or manual on both peers.",
  "Four: switch control connections from D T L S to T L S, so T L S one point three can negotiate M L KEM.",
 ]),
 dict(id="ike2", visual="checklist", params={"items": ["Reload to switch keying", "Open UDP 12346-12445", "ML-KEM: 8000 Secure", "Check platform support"], "top": 2.55, "gap": 1.08, "cz": 9.6},
      badge="BEFORE YOU SWITCH", warn=True, bullets=[], lines=[
  "Before you switch, four details.",
  "One: changing the I P sec keying method needs a router reload.",
  "Two: the data plane uses U D P twelve three four six to twelve four four five, not forty five hundred. Open them on firewalls and NAT devices.",
  "Three: M L KEM is supported only on Cisco eight thousand series secure routers.",
  "Four: P P K also runs on Catalyst eight thousand edge and I S R one thousand, but the Manager workflow is documented for the secure routers only.",
 ]),
 dict(id="res1", visual="sdwan", params={**G, "down": DOWN0, "downLabel": "OFFLINE",
      "flows": [{"path": RES1, "color": "coral", "at": 1, "tunnel": True}, {"path": RES1A, "color": "gold", "at": 2}],
      "hl": {"b1": 1, "hub": 1}}, badge="FIX 2: RESILIENT DATA PLANE",
      bullets=[(1, "IKEv2/IPsec to a hub"), (1, "BGP per service VRF"), (3, "Back to overlay on recovery")], lines=[
  "Fix two goes further: the resilient data plane.",
  "When a branch loses its controllers and its overlay, it brings up standard I K E version two I P sec tunnels to a hub, with B G P in the service V R F.",
  "They run independently of the control components.",
  "When any overlay B F D session or controller connection returns, it disables them and goes back to the overlay.",
 ]),
 dict(id="trig1", visual="checklist", params={"items": ["BFD down or GR expired", "No controller reachable", "Cold-boot delay expired", "Last-resort delay expired"], "top": 2.55, "gap": 1.08, "cz": 9.6},
      badge="WHEN IT KICKS IN", bullets=[], lines=[
  "It activates only when all four are true.",
  "One: every overlay B F D session is down, or graceful restart has expired.",
  "Two: no controller connection is available.",
  "Three: the cold-boot activation delay has expired, when it applies.",
  "Four: with a last-resort circuit, its delay has expired without the overlay returning.",
 ]),
 dict(id="cli1", visual="cli", params={"title": "BRANCH · RESILIENT TUNNEL", "note": "Excerpt, Cisco configuration example",
      "lines": [["interface Tunnel20", 0], ["  vrf forwarding 1", 0], ["  ip address 172.16.20.2 255.255.255.252", 0], ["  tunnel source GigabitEthernet0/0/0", 0],
                ["  tunnel destination 200.100.1.118", 0], ["  tunnel mode ipsec ipv4", 0], ["*  tunnel sdwan-resilient", 0],
                ["  tunnel protection ipsec profile IPSEC-PROFILE-T20", 0], ["!", 2], ["router bgp 65011", 2], ["  address-family ipv4 vrf 1", 2],
                ["*    distance 253 172.16.20.1 0.0.0.0", 2]]},
      badge="THE BRANCH SIDE", bullets=[], lines=[
  "On the branch, it's a normal I K E version two tunnel interface, plus one new command: tunnel S D-WAN resilient.",
  "The hub is an I K E version two responder with a virtual template and a B G P listen range.",
  "Cisco's example sets administrative distance two fifty three, so these routes lose to O M P while the overlay is up.",
  "Each resilient neighbor needs a unique distance above two fifty one.",
  "And route maps tag resilient routes and keep tunnel subnets out of your advertisements.",
 ]),
 dict(id="lim1", visual="checklist", params={"items": ["CLI only, no Manager", "No AAR, no data policy", "Route maps only", "IR1101/1835/8140/8340"], "top": 2.55, "gap": 1.08, "cz": 9.6},
      badge="THE LIMITS", warn=True, bullets=[], lines=[
  "Now the limits.",
  "It's configured in the C L I only. S D-WAN Manager configuration isn't supported.",
  "Application-aware routing and centralized data policies don't apply to resilient tunnels.",
  "Centralized control policies don't apply either, so filter with route maps.",
  "And the compatibility table lists four industrial router models, on twenty six point two point one or later. Check the current matrix first.",
 ]),
 dict(id="end1", visual="sdwan", params={**G, "down": DOWN0, "flows": [{"path": RES1, "color": "coral", "at": 0, "tunnel": True}, {"path": RES1A, "color": "gold", "at": 0},
      {"path": ["b2", "wan", "hub"], "color": "teal", "at": 0}], "hl": {"b1": 0, "hub": 0}}, badge="THE TAKEAWAY",
      bullets=[(1, "IKEv2 keying"), (2, "BGP backup to a hub"), (3, "Pick your branches")], lines=[
  "So, two answers to the same question.",
  "I K E version two keying keeps keys refreshing without the controllers.",
  "The resilient data plane gives selected branches a B G P backup path to a hub.",
  "If your controllers were unreachable for a day, which branches would you need still talking? Tell me in the comments.",
 ]),
]

BLOG = {"title": "CONTROLLERS DOWN?", "subtitle": "Cisco SD-WAN 26.2: IKEv2 keying + resilient data plane",
        "before": "DEFAULT: last state, keys via controllers", "after": "26.2: IKEv2/IPsec + BGP backup to a hub",
        "before_scene": "out1", "after_scene": "res1",
        "credit": "Based on: Resilient data plane, Catalyst SD-WAN High Availability Config Guide 26.x, Cisco"}

CREDIT = "Based on: Resilient data plane, Cisco Catalyst SD-WAN High Availability Configuration Guide, Release 26.x (Cisco)"
CREDIT_SCENES = ["hook1", "keys1", "out1", "ike1", "res1", "cli1", "end1"]

HOOK = {"tag": "CISCO SD-WAN 26.2", "line1": "LOSE THE CONTROLLERS,", "line2": "BRANCHES GET 12 HOURS", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
