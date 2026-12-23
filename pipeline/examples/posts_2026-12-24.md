# 2026-12-24 — LinkedIn posts (Shubhanshu Sharad Jaiswal)

=====BLOG=====
AWS Transit Gateway no longer routes on the destination alone. Policy-based routing, GA in commercial Regions since July and in both AWS GovCloud (US) Regions since December 14, sends only the flows that need a firewall through it.

𝗛𝗼𝘄 𝗔𝗪𝗦 𝗧𝗿𝗮𝗻𝘀𝗶𝘁 𝗚𝗮𝘁𝗲𝘄𝗮𝘆 𝗽𝗼𝗹𝗶𝗰𝘆 𝘁𝗮𝗯𝗹𝗲𝘀 𝘄𝗼𝗿𝗸
• A policy table replaces the route table on an attachment: one or the other, never both
• Rules match source and destination CIDR, source and destination port, and protocol. Empty fields match anything
• Each rule points to a route table, not a next hop. Rules run in ascending order (1 to 50,000) and the first match wins
• No match means the packet is dropped (implicit deny). (PacketDropCountNoPolicy metric, packets-lost-no-policy flow log field)

𝗗𝗲𝘀𝗶𝗴𝗻 𝘀𝗰𝗲𝗻𝗮𝗿𝗶𝗼: 𝗶𝗻𝘀𝗽𝗲𝗰𝘁 𝗼𝗻𝗲 𝘀𝘂𝗯𝗻𝗲𝘁
In the AWS example, rule 100 sends source 10.1.10.0/24 to tgw-rtb-firewall, and rule 200 catches everything else with tgw-rtb-default. After the match, routing is normal: traffic goes to the inspection VPC, the firewall hands it back, and the Transit Gateway looks up the destination in the firewall attachment's route table.
For stateful firewalls, AWS's reference design gives every forward rule a matching reverse rule, and appliance mode keeps both directions of a flow on the same firewall endpoint.

𝗢𝗻𝗲 𝘁𝗮𝗯𝗹𝗲, 𝗳𝗶𝘃𝗲 𝗽𝗮𝘁𝘁𝗲𝗿𝗻𝘀
• A trusted host pair that bypasses inspection
• Approved TCP 3306 replication sent direct, replies too
• Other spoke-to-spoke traffic inspected east-west
• Spoke A over Direct Connect, Spoke B over VPN
• A catch-all that sends the rest to inspection

𝗙𝗼𝘂𝗿 𝗰𝗵𝗲𝗰𝗸𝘀 𝗯𝗲𝗳𝗼𝗿𝗲 𝘆𝗼𝘂 𝗮𝘀𝘀𝗼𝗰𝗶𝗮𝘁𝗲
1. On a Site-to-Site VPN or Connect attachment, a policy table stops BGP route advertisements to that peer. Direct Connect keeps advertising its allowed prefixes
2. Disassociate the route table first, or the association fails
3. Port and protocol rules may not apply to fragments: add CIDR-only rules
4. 20 policy tables per transit gateway (not adjustable), 200 customer rules by default (adjustable)

No extra charge beyond standard Transit Gateway pricing. Check the user guide for your Region first.

Which flow would you pull out of your inspection path first?

Sources: AWS What's New on Transit Gateway policy-based routing GA (Jul 30 and Dec 14, 2026); AWS Networking blog "Introducing policy-based routing for AWS Transit Gateway" (Nov 19, 2026; diagram based on it); AWS Transit Gateway User Guide (policy tables, quotas, flow logs).

#AWS #TransitGateway #CloudNetworking #NetworkSecurity #AWSGovCloud
=====END=====

=====VIDEO=====
How do you firewall one subnet without hairpinning every VPC? AWS Transit Gateway policy-based routing, in 5:20 👇

00:00 Firewall one subnet, not every VPC
00:20 Why destination-only hurt
00:36 What AWS shipped
01:09 How a policy table works
01:33 First match wins
02:05 After the match
02:33 Mirror the return
02:54 One table, five patterns
03:28 When nothing matches
03:55 Four checks
04:42 The path
04:58 The takeaway

Sources: AWS What's New on Transit Gateway policy-based routing GA (Jul 30 and Dec 14, 2026); AWS Networking blog "Introducing policy-based routing for AWS Transit Gateway" (Nov 19, 2026; diagram based on it); AWS Transit Gateway User Guide (policy tables, quotas, flow logs).

#AWS #TransitGateway #CloudNetworking #NetworkSecurity
=====END=====
