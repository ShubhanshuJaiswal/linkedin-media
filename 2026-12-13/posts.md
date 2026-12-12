# 2026-12-13 — LinkedIn posts (Shubhanshu Sharad Jaiswal)

=====BLOG=====
How does on-prem reach every VPC in Google Cloud without a peering mesh?

Google's Cross-Cloud Network reference architecture answers it with one routing VPC and one Network Connectivity Center (NCC) hub. The NCC docs call the mechanism dynamic route exchange.

𝗧𝗵𝗲 𝗽𝗶𝗲𝗰𝗲𝘀
• Routing VPC: holds your hybrid spokes (Interconnect VLAN attachments, HA VPN tunnels or Router appliance VMs) and their Cloud Routers.
• Workload VPCs: join the same hub as VPC spokes, including from other projects.
• NCC hub: a global control plane that learns and distributes routes, with a read-only route table.

𝗧𝗵𝗲 𝗽𝗮𝘁𝗵
1. Learn: Cloud Routers in the routing VPC learn on-prem prefixes over BGP, and the hybrid spokes send them to the hub.
2. Distribute: the hub programs NCC dynamic routes into every VPC spoke and updates them as routes are advertised or withdrawn.
3. Advertise back: on-prem only learns the spoke subnets if you set the hybrid spoke's include import ranges to all IPv4 ranges, or add custom advertisements on the routing VPC's Cloud Routers.
4. Steer: Cloud Router turns on-prem MED into route priorities and adds an inter-region cost. The workload VPC's own routing mode doesn't matter, so steer with MED on-prem. Hybrid spokes support only legacy best path selection.

𝗪𝗵𝗮𝘁 𝗰𝗵𝗮𝗻𝗴𝗲𝗱 𝗼𝗻 𝗗𝗲𝗰 𝟭𝟬
• Hybrid spokes can now be in a different project from the hub (Preview). Until now they had to sit in the hub's project.
• The release notes clarify that one hub supports multiple routing VPC networks. For propagated Private Service Connect connections to reach on-prem, the routing VPC must also be a VPC spoke.

𝗖𝗵𝗲𝗰𝗸𝘀 𝗯𝗲𝗳𝗼𝗿𝗲 𝘆𝗼𝘂 𝗯𝘂𝗶𝗹𝗱
1. Mesh or star topology for the hub is irreversible.
2. Spokes can't have overlapping subnets.
3. Route exchange between hybrid and VPC spokes is IPv4 only.
4. Traffic entering through an attachment or tunnel that isn't a hybrid spoke on that hub is dropped.
5. A full mesh doesn't restrict traffic: use Cloud NGFW with CIDR-based rules, since tags don't work over NCC connected networks.

Check current NCC docs and quotas first.

Would you keep the routing VPC in the hub's project, or split it out with the new Preview?

Sources: Google Cloud Architecture Center, "Cross-Cloud Network inter-VPC connectivity using Network Connectivity Center" (diagram based on it); NCC docs "Route exchange with VPC spokes", "NCC overview", "VPC spokes overview"; NCC release notes (Dec 10, 2026).

#GoogleCloud #CloudNetworking #HybridCloud #NetworkArchitecture #BGP
=====END=====

=====VIDEO=====
How does on-prem reach every VPC without a peering mesh? Google Cloud NCC dynamic route exchange, step by step, in 5:27 👇

00:00 On-prem to every VPC: how?
00:18 The pieces
00:55 Step 1: learn over BGP
01:25 Step 2: the hub distributes
01:52 Step 3: advertise back
02:20 Which path wins (MED)
03:07 What changed on Dec 10
03:41 The silent drop
04:00 Four checks
04:37 The whole path
05:02 The takeaway

Sources: Google Cloud Architecture Center, "Cross-Cloud Network inter-VPC connectivity using Network Connectivity Center" (diagram based on it); NCC docs "Route exchange with VPC spokes" and "VPC spokes overview"; NCC release notes (Dec 10, 2026).

#GoogleCloud #CloudNetworking #HybridCloud #NetworkArchitecture
=====END=====
