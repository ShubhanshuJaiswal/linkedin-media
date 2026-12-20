# "Let a managed service into your VPC and it can reach on-prem": Google Cloud Private Service Connect interfaces
# (managed service egress) as a GCP design scenario, pegged to two GA releases (Dec 1, 2026 reserved static IPs;
# Dec 10, 2026 VPC-scoped DNS resolution for PSC interfaces).
# Sources: Google Cloud docs "About Private Service Connect interfaces", "About network attachments",
# "Configure security for network attachments", "Configure security for Private Service Connect interfaces",
# "Configure routing for Private Service Connect interfaces", "Private Service Connect" overview, VPC release notes
# (Dec 1 and Dec 10, 2026), Google Codelab "Private Service Connect Interface with DNS", and
# "Set up a Private Service Connect interface for ... resources" (Google Cloud AI platform docs).
# Open-loop structure: hook -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the new "psci" visual (cx 0): x -6..6, y -2.4..3.0.

ZONES = [{"x": -4.2, "y": 0.2, "w": 3.4, "h": 4.0, "color": "coral", "label": "PRODUCER VPC"},
         {"x": 1.3, "y": 0.35, "w": 5.8, "h": 4.3, "color": "teal", "label": "YOUR VPC"}]
NODES = [
 {"id": "pvm", "label": "PRODUCER VM", "kind": "pvm", "x": -4.2, "y": 1.0},
 {"id": "psub", "label": "PRODUCER NET", "kind": "vpc", "x": -4.2, "y": -1.0},
 {"id": "natt", "label": "ATTACHMENT /28", "kind": "natt", "x": -0.1, "y": 0.9},
 {"id": "dns", "label": "PRIVATE ZONE", "kind": "dnsz", "x": -0.1, "y": -1.1},
 {"id": "app", "label": "APP SUBNET", "kind": "app", "x": 2.75, "y": 1.75},
 {"id": "rest", "label": "RESTRICTED", "kind": "vpc", "x": 2.75, "y": 0.3},
 {"id": "onp", "label": "TO ON-PREM", "kind": "onprem", "x": 2.75, "y": -1.15},
]
LINKS = [["pvm", "natt", "tunnel"], ["pvm", "psub"], ["natt", "app"], ["natt", "rest"], ["natt", "onp"], ["natt", "dns", "ctrl"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}
TO_APP = ["pvm", "natt", "app"]
TO_REST = ["pvm", "natt", "rest"]
TO_ONP = ["pvm", "natt", "onp"]
CREDIT_TXT = "Based on: About Private Service Connect interfaces and Configure security for network attachments, Google Cloud"

SCENES = [
 dict(id="hook1", visual="psci", params={**G, "flows": [{"path": TO_APP, "color": "teal", "at": 0}, {"path": TO_ONP, "color": "coral", "at": 0},
      {"path": TO_REST, "color": "coral", "at": 0}], "hl": {"onp": 0, "natt": 1},
      "marks": [{"x": 2.75, "y": -1.85, "text": "REACHABLE", "color": "coral", "at": 0, "s": .26}]},
      badge=None, bullets=[], q=[[2, 1120, 440]], mech=[1, "FENCE THE ATTACHMENT", 2.5],
      kw=["on-prem", "fence the attachment", "!What attachment", "!one subnet", "which way"], lines=[
  "Let a managed service into your VPC, and it can reach on-prem.",
  "The fix has a name: fence the attachment.",
  "Wait, fence what? What attachment?",
  "The door that lets it reach one subnet, not your whole network.",
  "To see that door, ask which way the traffic starts.",
 ]),
 dict(id="dir1", visual="psci", params={**G, "flows": [{"path": ["pvm", "natt"], "color": "gold", "at": 2, "tunnel": True}], "hl": {"pvm": 2, "natt": 3},
      "marks": [{"x": -1.95, "y": 1.45, "text": "PRODUCER STARTS IT", "color": "gold", "at": 2, "s": .24}]},
      badge="WHO STARTS IT?", bullets=[],
      q=[[4, 1120, 440]], close=[2], kw=["your side", "endpoint", "the reverse", "managed service egress", "!address in yours"], lines=[
  "Most Private Service Connect designs start on your side.",
  "An endpoint lets your VPC open connections to a producer's service.",
  "An interface is the reverse: the producer starts the connection, into your VPC.",
  "Google calls this managed service egress.",
  "But how does a VM in someone else's project get an address in yours?",
 ]),
 dict(id="nic1", visual="psci", params={**G, "flows": [{"path": ["pvm", "psub"], "color": "blue", "at": 1}, {"path": ["pvm", "natt"], "color": "gold", "at": 2, "tunnel": True}],
      "hl": {"psub": 1, "natt": 3}, "marks": [{"x": -4.2, "y": -1.7, "text": "nic0", "color": "blue", "at": 1, "s": .26},
      {"x": -0.1, "y": 1.65, "text": "PSC INTERFACE IP", "color": "gold", "at": 3, "s": .26}]},
      badge="A SECOND NIC", bullets=[],
      q=[[4, 1120, 440]], close=[0], kw=["second network card", "nic0", "network attachment", "internal IP address", "!who decides"], lines=[
  "With a second network card.",
  "The producer VM has at least two NICs; nic zero stays in the producer's subnet.",
  "The interface asks to connect to a network attachment in your VPC.",
  "When you accept, Google gives it an internal I P address from the attachment's subnet.",
  "So who decides whether it gets in at all?",
 ]),
 dict(id="accept1", visual="psci", params={**G, "flows": [{"path": ["pvm", "natt"], "color": "gold", "at": 0, "tunnel": True}], "hl": {"natt": 1},
      "marks": [{"x": -0.1, "y": 1.65, "text": "ACCEPT_MANUAL", "color": "gold", "at": 2, "s": .26}]},
      badge="YOU ACCEPT IT", bullets=[],
      q=[[3, 1120, 440]], close=[0], kw=["on the attachment", "one subnet", "accept and reject lists", "!How far"], lines=[
  "You do, on the attachment.",
  "A network attachment is regional, and it's tied to one subnet in your VPC.",
  "It accepts automatically, or manually against accept and reject lists of project I Ds or service class I Ds.",
  "So now it's in. How far can it go?",
 ]),
 dict(id="trans1", visual="psci", params={**G, "flows": [{"path": TO_APP, "color": "teal", "at": 1}, {"path": TO_REST, "color": "coral", "at": 2},
      {"path": TO_ONP, "color": "coral", "at": 3}], "hl": {"rest": 2, "onp": 3},
      "marks": [{"x": 2.75, "y": -1.85, "text": "TRANSITIVE", "color": "coral", "at": 3, "s": .26}]},
      badge="HOW FAR?", warn=True, bullets=[], q=[[4, 1120, 440]], close=[0],
      kw=["Further", "bidirectional and transitive", "anything your VPC is connected to", "on-premises", "!routing"], lines=[
  "Further than you'd think.",
  "Google's docs say these connections are bidirectional and transitive.",
  "Producer workloads can reach anything your VPC is connected to, if you allow it.",
  "Other VPC networks. Your on-premises networks.",
  "So what stops it? The producer's own routing?",
 ]),
 dict(id="route1", visual="cli", params={"title": "PRODUCER VM · GUEST OS", "note": "Configure routing for PSC interfaces, Google Cloud", "lines": [
      ["! one route per consumer subnet, via the interface's gateway", 1],
      ["*sudo ip route add CONSUMER_SUBNET_RANGE via GATEWAY_IP dev OS_INTERFACE_NAME", 1],
      ["sudo ip route flush cache", 1],
      ["! firewall rules on the interface: set by the consumer", 2],
      ["! producer filters in the guest OS (iptables INPUT ... -j DROP)", 3]]},
      badge="THE PRODUCER'S SIDE", bullets=[], q=[[4, 1120, 440]], close=[0],
      kw=["isn't yours", "guest OS", "can't control firewall rules", "iptables", "!What protects you"], lines=[
  "Partly, but that routing isn't yours.",
  "The producer adds routes in the guest O S, one per consumer subnet, via the interface's gateway.",
  "It can't control firewall rules on the interface, because the interface lives in your network.",
  "It can only filter in the guest, with I P tables, to drop connections you start.",
  "So the producer's controls protect the producer. What protects you?",
 ]),
 dict(id="fence1", visual="psci", params={**G, "flows": [{"path": TO_APP, "color": "teal", "at": 3}], "hl": {"natt": 1, "app": 3},
      "down": {"rest": 2, "onp": 2}, "downLabel": "DENIED",
      "marks": [{"x": -0.55, "y": 1.65, "text": "DENY ALL EGRESS 65534", "color": "coral", "at": 2, "s": .26},
                {"x": 2.75, "y": 2.45, "text": "ALLOW 1000", "color": "teal", "at": 3, "s": .26}]},
      badge="FENCE THE ATTACHMENT", bullets=[],
      q=[[5, 1120, 440]], close=[0], kw=["one range", "/28", "deny all egress", "allow egress", "!don't control those tags", "!right host"], lines=[
  "Your own firewall, written around one range.",
  "Google's example uses the attachment subnet, a slash twenty-eight, as the source of every rule.",
  "Priority sixty-five thousand five hundred thirty-four: deny all egress from that subnet.",
  "Priority one thousand: allow egress only to the subnet the service needs, plus a matching ingress allow.",
  "Use I P ranges, not the producer's network tags, because you don't control those tags.",
  "That's the fence. But how does the service find the right host?",
 ]),
 dict(id="dns1", visual="psci", params={**G, "flows": [{"path": ["pvm", "natt", "dns"], "color": "gold", "at": 1}], "hl": {"dns": 1},
      "marks": [{"x": -0.1, "y": -1.8, "text": "NO DNS PEERING", "color": "gold", "at": 2, "s": .26}]},
      badge="NEW: DEC 10, 2026", bullets=[],
      q=[[4, 1120, 440]], close=[0], kw=["by name", "generally available", "private zone records", "!only on the interface", "!goes through"], lines=[
  "As of December tenth, by name.",
  "V P C scoped D N S resolution for these interfaces is now generally available.",
  "Producer workloads resolve the Cloud D N S private zone records your VPC can see, without D N S peering.",
  "It's off by default, only on the interface, and set when the VM is created.",
  "So a name resolves. Does that mean the connection goes through?",
 ]),
 dict(id="dns2", visual="psci", params={**G, "flows": [{"path": TO_APP, "color": "teal", "at": 2}, {"path": TO_REST, "color": "coral", "at": 2}],
      "hl": {"app": 2}, "down": {"rest": 2}, "downLabel": "TIMED OUT",
      "marks": [{"x": 2.75, "y": 2.45, "text": "HTTP 200", "color": "teal", "at": 2, "s": .26},
                {"x": 2.75, "y": -0.4, "text": "RESOLVED, DENIED", "color": "coral", "at": 2, "s": .22}]},
      badge="NAMES ARE NOT DOORS", bullets=[], q=[[3, 1120, 440]], close=[0],
      kw=["that's the point", "two consumer hosts", "!times out", "!rebuilds the VM"], lines=[
  "No, and that's the point.",
  "In Google's codelab, the producer resolves two consumer hosts.",
  "One answers H T T P two hundred. The other resolves, then times out on the egress deny rule.",
  "Names don't open doors. So what happens to the address when the producer rebuilds the VM?",
 ]),
 dict(id="static1", visual="psci", params={**G, "flows": [{"path": ["pvm", "natt"], "color": "gold", "at": 0, "tunnel": True}], "hl": {"natt": 1},
      "marks": [{"x": -0.1, "y": 1.65, "text": "RESERVED", "color": "gold", "at": 1, "s": .26},
                {"x": -4.2, "y": 1.75, "text": "REPLACED", "color": "blue", "at": 1, "s": .26}]},
      badge="NEW: DEC 1, 2026", bullets=[(1, "Static internal IP: GA")],
      q=[[3, 1120, 440]], close=[0], kw=["keep it", "static internal IP", "!stops working", "!before you accept"], lines=[
  "Since December first, it can keep it.",
  "Producers can reserve a static internal I P from your attachment subnet that survives when the VM is deleted or replaced.",
  "It stops working if you replace the attachment subnet or remove the producer's authorization.",
  "Which leaves the limits. What should you check before you accept?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["One tenant per VM", "Deny-all egress", "Size the subnet", "Interface caps"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]], close=[0],
      kw=["Four checks", "!multi-tenant", "deny all egress", "/28", "9 virtual", "!the order"], lines=[
  "Four checks.",
  "One: Google advises against multi-tenant VMs. One consumer disconnecting cuts off the others.",
  "Two: start at deny all egress, then open only what's needed.",
  "Three: size the subnet. Google's AI platform recommends a slash twenty-eight, and you can't delete it while an attachment uses it.",
  "Four: a VM takes up to nine virtual or fifteen dynamic interfaces, depending on v C P Us.",
  "Now step back. Did you notice the order we went in?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Who starts it", "Who lets it in", "How far it goes", "What fences it"]},
      badge="THE WHOLE PATH", bullets=[], close=[0], kw=["where it starts", "the producer", "accept list", "anywhere", "/28"], lines=[
  "We followed the traffic from where it starts.",
  "Who starts it: the producer.",
  "Who lets it in: your attachment's accept list.",
  "How far it goes: anywhere your VPC reaches.",
  "And what fences it: your firewall rules on one slash twenty-eight.",
 ]),
 dict(id="end1", visual="psci", params={**G, "flows": [{"path": TO_APP, "color": "teal", "at": 0}], "hl": {"natt": 0, "app": 1},
      "down": {"rest": 0, "onp": 0}, "downLabel": "DENIED",
      "marks": [{"x": -0.1, "y": 1.65, "text": "FENCED", "color": "teal", "at": 0, "s": .26}]},
      badge="THE TAKEAWAY", bullets=[], close=[1], kw=["whole network", "Fence the attachment", "comments"], lines=[
  "So how do you let a managed service in without handing it your whole network?",
  "Fence the attachment subnet, and let it in by name, not by reach.",
  "Which managed service already has an interface in your VPC? Tell me in the comments.",
 ]),
]

BLOG = {"title": "FENCE THE ATTACHMENT", "subtitle": "GCP Private Service Connect interfaces",
        "before": "OPEN: transitive reach into your network", "after": "FENCED: one subnet allowed, the rest denied",
        "before_scene": "trans1", "after_scene": "fence1",
        "credit": "Based on: About PSC interfaces + network attachment security docs, Google Cloud"}

CREDIT = CREDIT_TXT
CREDIT_SCENES = ["hook1", "dir1", "nic1", "accept1", "trans1", "fence1", "dns1", "dns2", "static1", "end1"]

HOOK = {"tag": "GOOGLE CLOUD · PSC", "line1": "A SERVICE NIC IN YOUR", "line2": "VPC CAN REACH ON-PREM", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
