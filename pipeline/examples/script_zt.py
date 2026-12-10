# "Zero inbound ports. How do users get in?": Zscaler Private Access (ZPA) inside-out brokering, as a Zero Trust design scenario.
# Sources: Zscaler reference architecture "Zero Trust Access to Private Apps in AWS with Zscaler Private Access" (help.zscaler.com, (c) 2025);
# NIST SP 800-207 "Zero Trust Architecture" (sections 2.1, 3, 3.2).
# Open-loop structure (house style since 2026-12-10): hook question -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the "zt" visual (cx 0): x -6..6, y -2.4..3.0

ZONES = [{"x": 0.0, "y": 2.25, "w": 4.2, "h": 1.15, "color": "coral", "label": "ZSCALER CLOUD"},
         {"x": 3.75, "y": -1.0, "w": 4.6, "h": 3.1, "color": "teal", "label": "YOUR VPC"}]
NODES = [
 {"id": "user", "label": "USER + CLIENT", "kind": "client", "x": -4.4, "y": 1.2},
 {"id": "idp", "label": "SAML IdP", "kind": "idp", "x": -4.4, "y": -1.4},
 {"id": "se", "label": "SERVICE EDGE", "kind": "sse", "x": 0.0, "y": 2.2},
 {"id": "ac1", "label": "APP CONNECTOR", "kind": "pep", "x": 2.75, "y": -0.05},
 {"id": "ac2", "label": "APP CONNECTOR", "kind": "pep", "x": 2.75, "y": -1.95},
 {"id": "app", "label": "PRIVATE APP", "kind": "app", "x": 4.85, "y": -1.0},
]
LINKS = [["user", "se", "tunnel"], ["ac1", "se", "tunnel"], ["ac2", "se", "tunnel"], ["ac1", "app"], ["ac2", "app"], ["user", "idp", "ctrl"]]
Z = {"zones": ZONES, "nodes": NODES, "links": LINKS}
OUT = [{"path": ["ac1", [1.6, 1.4], "se"], "color": "gold", "at": 0, "tunnel": True}, {"path": ["ac2", [1.9, -0.2], [1.2, 1.5], "se"], "color": "gold", "at": 0, "tunnel": True}]
TAG0 = [["INBOUND PORTS OPEN: 0", "coral"]]

SCENES = [
 dict(id="hook1", visual="zt", params={**Z, "flows": OUT + [{"path": ["user", "se"], "color": "blue", "at": 0, "tunnel": True}], "hl": {"app": 0, "se": 1}, "tags": TAG0},
      badge=None, bullets=[], q=[[2, 600, 520]], mech=[1, "INSIDE-OUT BROKERING", 2.5], kw=["zero inbound ports", "inside-out brokering", "!what does that mean", "connects out"], lines=[
  "How do users reach a private app with zero inbound ports?",
  "The answer has a name: inside-out brokering.",
  "Wait, what does that mean? Nobody can connect in?",
  "Right. Nobody connects in. Everything connects out, and something in the middle decides.",
 ]),
 dict(id="parts1", visual="zt", params={**Z, "hl": {"user": 1, "se": 2, "ac1": 3, "ac2": 3, "app": 4}},
      badge="FOUR PARTS", bullets=[],
      q=[[5, 600, 520]], kw=["Four parts", "Client Connector", "brokers the connections", "App Connectors", "private subnet", "!hear from a user"], close=[0], lines=[
  "So what's in the middle? Four parts, from Zscaler's A W S reference architecture.",
  "On the user's device, Client Connector, a lightweight app.",
  "In the Zscaler cloud, the Z P A Service Edge, which brokers the connections.",
  "Next to your apps, App Connectors, which deliver authorized user traffic to applications.",
  "And the private app itself, in a private subnet.",
  "But if nothing gets in, how does a connector ever hear from a user?",
 ]),
 dict(id="out1", visual="zt", params={**Z, "flows": [{"path": ["ac1", [1.6, 1.4], "se"], "color": "gold", "at": 1, "tunnel": True}, {"path": ["ac2", [1.9, -0.2], [1.2, 1.5], "se"], "color": "gold", "at": 1, "tunnel": True},
      {"path": ["user", "se"], "color": "blue", "at": 3, "tunnel": True}], "hl": {"ac1": 1, "ac2": 1, "user": 3}, "tags": [["OUTBOUND ONLY", "gold"]]},
      badge="STEP 1: CONNECT OUT", bullets=[(1, "Outbound tunnel to nearest edge"), (2, "Behind a NAT gateway"), (3, "Client: its own tunnel")],
      q=[[4, 600, 520]], kw=["calls out", "never accepts", "NAT gateway", "different Service Edge", "!Who decides"], close=[0], lines=[
  "It calls out first.",
  "Each App Connector builds a tunnel outbound to the nearest Service Edge, and never accepts connections from the internet.",
  "In A W S, they sit behind a N A T gateway, so nothing inbound is needed.",
  "The user's Client Connector builds its own tunnel, maybe to a different Service Edge.",
  "So two tunnels meet in the cloud. Who decides whether they ever get joined?",
 ]),
 dict(id="decide1", visual="zt", params={**Z, "flows": [{"path": ["user", "se"], "color": "blue", "at": 1, "tunnel": True}, {"path": ["user", "idp"], "color": "gold", "at": 2}],
      "hl": {"se": 0, "idp": 2}, "tags": [["POLICY DECISION", "gold"]]},
      badge="STEP 2: DECIDE", bullets=[(1, "Request goes to the edge"), (2, "SAML IdP + SCIM"), (3, "Group, device, auth method")],
      q=[[4, 600, 520]], kw=["Service Edge", "policy decision", "SCIM", "managed", "!the answer is no"], close=[0], lines=[
  "The Service Edge does.",
  "Client Connector sends each internal-app request to the Service Edge for a policy decision.",
  "Users authenticate with your S A M L identity provider, and S C I M updates their authorization when your directory changes.",
  "Policy can use group or department, whether the device is managed, and how the user authenticated.",
  "Rules are first match, no nesting. So what happens when the answer is no?",
 ]),
 dict(id="deny1", visual="zt", params={**Z, "flows": [{"path": ["user", "se"], "color": "coral", "at": 0, "tunnel": True}],
      "hl": {"se": 0}, "down": {"app": 1}, "downLabel": "HIDDEN", "tags": [["DENIED BY POLICY", "coral"]]},
      badge="IF POLICY SAYS NO", warn=True, bullets=[(1, "App does not resolve"), (2, "Invisible to unauthorized users")],
      q=[[3, 600, 520]], kw=["disappears", "does not resolve", "never exposed", "!what actually connects"], close=[0], lines=[
  "The app disappears.",
  "If the user is blocked by policy, the application does not resolve. For that user, it does not exist.",
  "Zscaler says the apps are never exposed to the internet, so unauthorized users can't see them.",
  "And when the answer is yes, what actually connects the two sides?",
 ]),
 dict(id="allow1", visual="zt", params={**Z, "flows": [{"path": ["user", "se", [1.6, 1.4], "ac1", "app"], "color": "teal", "at": 1}], "hl": {"se": 1, "ac1": 1, "app": 2},
      "tags": [["ONE MICROTUNNEL PER APP", "teal"]]},
      badge="STEP 3: STITCH", bullets=[(1, "Per-app microtunnel"), (2, "Inside TLS"), (3, "User never on the network")],
      q=[[4, 600, 520]], kw=["microtunnel", "that one app", "never placed on the network", "no lateral movement", "!Which one"], close=[0], lines=[
  "A microtunnel, per application.",
  "The Service Edge tells both sides to build a microtunnel for that one app, inside the tunnels they already have.",
  "Traffic rides inside T L S, and the user is never placed on the network.",
  "So, in Zscaler's words, there's no lateral movement on the user's part.",
  "But you run more than one connector. Which one gets the session?",
 ]),
 dict(id="pick1", visual="zt", params={**Z, "flows": [{"path": ["user", "se", [1.9, -0.2], "ac2", "app"], "color": "teal", "at": 1}], "hl": {"ac1": 2, "ac2": 1}},
      badge="WHICH CONNECTOR?", bullets=[(1, "Nearest connector"), (2, "2 ms = equal, then load"), (3, "Health: 20/s, 6,000 targets")],
      q=[[4, 600, 520]], kw=["closest", "nearest connector", "load decides", "ignored", "!group all of this"], close=[0], lines=[
  "The closest one.",
  "The Service Edge steers traffic to the nearest connector. Across connector groups, distance to the user decides.",
  "Any connector within two milliseconds of the fastest response counts as equal distance, and then load decides.",
  "Health checks top out at twenty checks per second and six thousand targets. Targets beyond that are ignored.",
  "Which raises the real design question. How do you group all of this?",
 ]),
 dict(id="objs1", visual="loop", params={"items": ["APP SEGMENT", "SERVER GROUP", "CONN. GROUP"]},
      badge="THREE OBJECTS", bullets=[], q=[[5, 640, 330]], kw=["three objects", "question", "one segment", "maps", "same VPC", "!where exactly"], close=[0], lines=[
  "With three objects, chained together.",
  "Each one answers a different question.",
  "An application segment groups applications that share access ports, and an application can only be in one segment.",
  "A server group maps that segment to one or more App Connector groups.",
  "And connectors in a group must have access to the same applications, and should sit in the same V P C.",
  "So where exactly do those connectors go in A W S?",
 ]),
 dict(id="aws1", visual="zt", params={**Z, "flows": OUT, "hl": {"ac1": 1, "ac2": 1}, "tags": [["AZ A: APP CONNECTOR", "teal"], ["AZ B: APP CONNECTOR", "teal"]]},
      badge="PLACEMENT IN AWS", bullets=[(1, "2+ per group, across AZs"), (2, "One group per region"), (3, "ASG min + desired: 2+")],
      q=[[4, 600, 520]], kw=["close to the applications", "Availability Zones", "per region", "fail to launch", "!Which ones"], close=[0], lines=[
  "As close to the applications as possible.",
  "Deploy them in groups of two or more for redundancy, ideally across Availability Zones in one region.",
  "Keep one connector group per region, and don't spread a group across regions.",
  "With Auto Scaling, keep minimum and desired at two or more, and the provisioning key's maximum at or above the group's, or new connectors fail to launch.",
  "And four rules are easy to break without noticing. Which ones?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["No TLS interception", "Open path to apps", "Egress to all edges", "No server-to-client"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]], kw=["four checks", "TLS interception", "two-way access", "every Service Edge", "server-to-client", "!the pattern"], close=[0], lines=[
  "Four checks, straight from the document.",
  "One: connector traffic must not pass through any inline or man-in-the-middle T L S interception.",
  "Two: connectors need two-way access to the apps, without A C L or firewall interference.",
  "Three: allow all destinations outbound, or make sure every Service Edge address is reachable.",
  "Four: server-to-client traffic isn't supported.",
  "Now step back. Did you notice the pattern in every step?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Connect out", "Decide per session", "Hide on deny", "Stitch per app"]},
      badge="THE WHOLE PATH", bullets=[], kw=["NIST SP 800-207", "nothing listens", "per-session", "doesn't resolve", "enables, monitors"], close=[0], lines=[
  "It's one loop, and NIST S P eight hundred dash two oh seven describes it.",
  "Connect out: nothing listens on the internet.",
  "Decide per session: NIST says access to each resource is granted on a per-session basis.",
  "Hide on deny: the app doesn't resolve.",
  "Stitch per app: in NIST terms, the enforcement point enables, monitors and terminates each connection.",
 ]),
 dict(id="end1", visual="zt", params={**Z, "flows": OUT + [{"path": ["user", "se", [1.6, 1.4], "ac1", "app"], "color": "teal", "at": 0}], "hl": {"se": 0, "app": 1}, "tags": TAG0},
      badge="THE TAKEAWAY", bullets=[(1, "Out, decide, stitch")], kw=["zero inbound ports", "connects out", "inbound port"], close=[1], lines=[
  "So, how do users reach a private app with zero inbound ports?",
  "They never come in. The app connects out, the cloud decides, and only an allowed session gets stitched through.",
  "Which of your apps still needs an inbound port? Tell me in the comments.",
 ]),
]

BLOG = {"title": "ZERO INBOUND PORTS", "subtitle": "How ZPA brokers access to private apps",
        "before": "DENY: the app does not resolve", "after": "ALLOW: one microtunnel per app",
        "before_scene": "deny1", "after_scene": "allow1",
        "credit": "Based on: Zero Trust Access to Private Apps in AWS with ZPA, Zscaler"}

CREDIT = "Based on: Zero Trust Access to Private Apps in AWS with Zscaler Private Access, Zscaler reference architecture"
CREDIT_SCENES = ["hook1", "parts1", "out1", "decide1", "deny1", "allow1", "pick1", "aws1", "end1"]

HOOK = {"tag": "ZERO TRUST · ZPA", "line1": "NO INBOUND PORTS OPEN", "line2": "HOW DO USERS GET IN?", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
