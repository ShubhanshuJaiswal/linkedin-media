# Day 1: "NSX and your physical fabric finally speak the same language" (EVPN-VXLAN interop, VCF 9.1). ~5 min.
# Sources: VMware VCF blog (May 5, 2026, Arista EVPN interop, VCF 9.1); Cisco blog (Sep 2, 2026, Nexus One + VCF);
# RFC 7348 (VXLAN), RFC 7432 (BGP EVPN), RFC 8365 (EVPN overlay), RFC 8926 (Geneve).
# Layout for the "net" visual: x -6..6, y -2.4..3.0
OLD_NODES = [
 {"id": "s1", "label": "SPINE", "kind": "spine", "x": -1.6, "y": 2.6}, {"id": "s2", "label": "SPINE", "kind": "spine", "x": 1.6, "y": 2.6},
 {"id": "l1", "label": "LEAF", "kind": "leaf", "x": -4.2, "y": .9}, {"id": "l2", "label": "LEAF", "kind": "leaf", "x": -1.4, "y": .9},
 {"id": "l3", "label": "LEAF", "kind": "leaf", "x": 1.4, "y": .9}, {"id": "l4", "label": "BORDER", "kind": "leaf", "x": 4.2, "y": .9},
 {"id": "e1", "label": "NSX EDGE", "kind": "edge", "x": -4.2, "y": -.9},
 {"id": "h1", "label": "ESXi", "kind": "host", "x": -1.4, "y": -.9}, {"id": "h2", "label": "ESXi", "kind": "host", "x": 1.4, "y": -.9},
 {"id": "bm", "label": "BARE METAL", "kind": "host", "x": 4.2, "y": -.9},
]
OLD_LINKS = [["s1", "l1"], ["s1", "l2"], ["s1", "l3"], ["s1", "l4"], ["s2", "l1"], ["s2", "l2"], ["s2", "l3"], ["s2", "l4"],
             ["l1", "e1"], ["l2", "h1"], ["l3", "h2"], ["l4", "bm"]]
NEW_NODES = [n for n in OLD_NODES if n["id"] != "e1"] + [{"id": "rc", "label": "ROUTE CTRL", "kind": "gw", "x": -4.2, "y": -.9}]
NEW_LINKS = [l for l in OLD_LINKS if "e1" not in l]

SCENES = [
 dict(id="hook1", visual="net", params={"nodes": OLD_NODES, "links": OLD_LINKS, "theme": "split",
      "flows": [{"path": ["h1", "l2", "s1", "l1", "e1", "l1", "s2", "l4", "bm"], "color": "coral", "at": 0}],
      "hl": {"e1": 0}}, badge=None, bullets=[], lines=[
  "Most data centers run two networks on the same cables, and they barely talk to each other.",
  "When a virtual machine wants to reach a bare metal server one rack away, the packet often takes a detour through a box in the middle.",
  "That box is the NSX edge. And for years, it's been the bottleneck nobody wanted to talk about.",
  "VMware Cloud Foundation nine point one changes that. Here's how, in five minutes.",
 ]),
 dict(id="old1", visual="encap", params={"left": "GENEVE", "right": "VXLAN", "lsub": "NSX OVERLAY · UDP 6081", "rsub": "FABRIC OVERLAY · UDP 4789"}, badge="TWO OVERLAYS", bullets=[(1, "NSX: Geneve, RFC 8926"), (2, "Fabric: VXLAN EVPN")], lines=[
  "First, the old picture.",
  "Inside the virtual world, NSX builds its own overlay between hypervisors, using a protocol called Geneve.",
  "Underneath, a modern physical fabric usually runs its own overlay too: VXLAN, with BGP EVPN as the control plane.",
  "Two overlays, two control planes, two teams. And they only meet at one place.",
 ]),
 dict(id="old2", visual="net", params={"nodes": OLD_NODES, "links": OLD_LINKS, "theme": "split",
      "flows": [{"path": ["h2", "l3", "s2", "l1", "e1", "l1", "s1", "l4", "bm"], "color": "coral", "at": 1}],
      "hl": {"e1": 0}}, badge="THE MEETING POINT", warn=True, bullets=[(1, "Edge VMs route north-south"), (3, "Stitched VLAN by VLAN")], lines=[
  "That place is the edge cluster.",
  "Traffic leaving the virtual network goes through edge nodes, which run BGP toward the physical fabric over VLAN uplinks.",
  "Every tenant you add means another VRF and more VLANs to stitch by hand on both sides.",
  "Cisco describes the old model as static stitching, VLAN by VLAN and VRF by VRF.",
  "And every packet leaving the virtual world funnels through the same few edge nodes.",
 ]),
 dict(id="old3", visual="checklist", params={"items": ["Edge-only servers", "Central choke point", "Manual stitching", "Two teams, two tools"]}, badge="THE HIDDEN COST", warn=True, bullets=[], lines=[
  "So what does that cost you?",
  "Servers that do nothing but run edge nodes.",
  "A central choke point that has to scale with all of your north-south traffic.",
  "Manual handoffs that grow with every new tenant.",
  "And two teams who each own half of the path, which is exactly where outages hide.",
 ]),
 dict(id="new1", visual="net", params={"nodes": NEW_NODES, "links": NEW_LINKS, "theme": "unified",
      "bgp": [["rc", "l4"]], "bgpAt": 1, "hl": {"l4": 2, "rc": 1}}, badge="VCF 9.1", bullets=[(1, "MP-BGP EVPN peering"), (2, "Arista + Cisco Nexus One")], lines=[
  "Here's what changed.",
  "In VCF nine point one, a component called the VCF route controller peers directly with the fabric's EVPN gateway, using standard M P B G P E V P N.",
  "VMware announced it with Arista in May twenty twenty six, and Cisco now documents the same model for Nexus One fabrics.",
  "No proprietary glue. Just the same EVPN your fabric already speaks.",
 ]),
 dict(id="evpn1", visual="routes", params={"left": "VCF", "right": "FABRIC",
      "lr": ["Type 5 · 10.1.1.11/32", "Type 5 · 10.1.1.12/32", "Next hop: ESXi TEP"], "rl": ["Type 5 · 10.20.0.0/16", "Type 5 · 0.0.0.0/0"]}, badge="EVPN TYPE 5", bullets=[(1, "VCF → fabric: /32 per workload"), (3, "Fabric → VCF: subnets or default")], lines=[
  "The routes that move are EVPN route type five, which are IP prefix routes.",
  "From the virtual side, the route controller advertises a slash thirty two for each workload, pointing at the ESXi host's tunnel endpoint.",
  "So the fabric knows exactly which host every workload lives on.",
  "From the fabric side, the gateway advertises subnets, or simply a default route per VRF.",
  "If those host routes get too many, you can summarize them at the gateway.",
 ]),
 dict(id="vni1", visual="loop", params={"items": ["TRANSIT GW", "L3 VNI", "FABRIC VRF"]}, badge="TENANTS = VRFs", bullets=[(2, "1 Transit GW = 1 L3VNI")], lines=[
  "Tenancy lines up the same way.",
  "In VCF, virtual private clouds connect through a transit gateway.",
  "Each transit gateway maps one to one to a layer three VNI in the fabric.",
  "And that layer three VNI is the fabric's VRF.",
  "So a tenant in VCF and a VRF in the fabric become the same thing.",
  "One plan for segmentation, end to end.",
 ]),
 dict(id="data1", visual="net", params={"nodes": NEW_NODES, "links": NEW_LINKS, "theme": "unified",
      "flows": [{"path": ["h1", "l2", "s1", "l4", "bm"], "color": "teal", "at": 1, "tunnel": True}], "hl": {"h1": 1}}, badge="THE NEW DATA PATH", bullets=[(1, "VXLAN from the ESXi TEP"), (3, "No edge VM in the path")], lines=[
  "Now watch the packet again.",
  "The workload sends it, and the ESXi host's tunnel endpoint wraps it in VXLAN.",
  "It crosses the fabric straight to the gateway and on to the destination leaf.",
  "There's no edge node in the path. Both vendors make the same point: edge nodes drop out of the distributed data path.",
  "The fabric routes the traffic the way it routes everything else: in hardware, at line rate.",
 ]),
 dict(id="enc1", visual="encap", params={"stack": ["OUTER ETH", "OUTER IP", "UDP 4789", "VXLAN HDR", "INNER FRAME"]}, badge="WHAT GETS ADDED", bullets=[(1, "~50 bytes of overhead"), (2, "16 million segments")], lines=[
  "A quick reminder of what VXLAN adds.",
  "An outer Ethernet header, an outer IP header, UDP on port forty seven eighty nine, and an eight byte VXLAN header. About fifty bytes in total.",
  "Inside that header is a twenty four bit network identifier, which gives you around sixteen million segments.",
  "That's why the MTU on your hosts and your fabric still matters.",
 ]),
 dict(id="plan1", visual="checklist", params={"items": ["MTU end to end", "Host-route scale", "VRF ↔ VNI numbering", "Support matrix"]}, badge="BEFORE YOU DESIGN IT", bullets=[], lines=[
  "If you're planning this, check four things first.",
  "One: MTU, from every ESXi TEP to every gateway and leaf.",
  "Two: route scale. A slash thirty two per workload adds up fast, so decide where you summarize.",
  "Three: a single numbering plan for VRFs and layer three VNIs, shared by both teams.",
  "Four: your vendor's support matrix. Check exact versions and platforms before you promise anything to a customer.",
 ]),
 dict(id="end1", visual="net", params={"nodes": NEW_NODES, "links": NEW_LINKS, "theme": "unified",
      "flows": [{"path": ["h1", "l2", "s1", "l4", "bm"], "color": "teal", "at": 0, "tunnel": True}, {"path": ["h2", "l3", "s2", "l1", "rc"], "color": "gold", "at": 0}]}, badge="THE TAKEAWAY", bullets=[(0, "One fabric, one control plane")], lines=[
  "The big shift is simple.",
  "The virtual network stops being a separate island behind an edge, and becomes just another set of endpoints on your EVPN fabric.",
  "Fewer boxes, fewer handoffs, and one control plane that both teams can read.",
  "Would you remove the edge from your north-south path, or keep it for services? Tell me in the comments.",
 ]),
]

# Blog image: two caption-free frames (scene ids below, taken 0.7 s before each scene ends) under a headline.
BLOG = {"title": "NSX + YOUR EVPN FABRIC", "subtitle": "VCF 9.1 takes the edge out of the path",
        "before": "BEFORE: through the NSX edge", "after": "VCF 9.1: straight into the fabric", "before_scene": "old2", "after_scene": "data1"}

THUMB = {"left": {"visual": "net", "params": {"nodes": OLD_NODES, "links": OLD_LINKS, "theme": "split", "hl": {"e1": 0}, "still": True}, "label": "BEFORE"},
         "right": {"visual": "net", "params": {"nodes": NEW_NODES, "links": NEW_LINKS, "theme": "unified", "still": True}, "label": "VCF 9.1"},
         "line1": "NSX + EVPN", "line2": "NO EDGE IN PATH"}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))

HOOK = {"tag": "VCF 9.1", "line1": "YOUR NSX EDGE", "line2": "IS THE BOTTLENECK", "dur": 5}
