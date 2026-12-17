# 2026-12-18 — LinkedIn posts (Shubhanshu Sharad Jaiswal)

=====BLOG=====
One compromised camera on a flat branch VLAN can talk to every laptop on that VLAN. What would stop it?

CISA's microsegmentation guidance: in a flat network, a compromised endpoint can scan for and reach other systems. On December 3, Zscaler linked this to CISA's November 30 alert on agentic attack frameworks. Its Zero Trust Branch answer is a "network of one".

𝗧𝗵𝗲 𝗶𝗱𝗲𝗮
Every device gets a /32 netmask, so it sees itself as the only address in its subnet. Even the printer on the next port is off-subnet, and the default gateway becomes the next hop for all traffic.

𝗪𝗵𝗼 𝗶𝘀 𝘁𝗵𝗲 𝗴𝗮𝘁𝗲𝘄𝗮𝘆
• A branch appliance next to the core switch, on a trunk port
• The switch's SVI for that VLAN is turned off, so the appliance becomes the default gateway
• Usually two appliances, active/standby

𝗛𝗼𝘄 𝗱𝗲𝘃𝗶𝗰𝗲𝘀 𝗴𝗲𝘁 𝗮 /𝟯𝟮
• DHCP devices: at lease renewal the appliance (as a DHCP proxy) changes the mask to /32. An existing DHCP server or relay can set it with option 1.
• Static devices: Zscaler provides scripts to change the netmask without downtime.
• No agent on the endpoint. CISA notes that legacy, IoT and OT devices often can't run one.

𝗪𝗵𝗮𝘁 𝗱𝗲𝗰𝗶𝗱𝗲𝘀
Devices are classified by type, OS or custom attributes. Rules limit traffic between device types, regions or org units; Zscaler's examples are blocking cameras from printers and blocking internal RDP. The data sheet says unknown MACs can be isolated automatically, and a ransomware kill switch (one click or API, levels Green to Red) can block risky ports and protocols or cut off whole zones.

𝗟𝗲𝗮𝘃𝗶𝗻𝗴 𝘁𝗵𝗲 𝗯𝗿𝗮𝗻𝗰𝗵
Traffic goes out over an outbound TLS connection to the Zero Trust Exchange: internet and SaaS via ZIA, private apps via ZPA. Zscaler documents gateway mode or one-arm mode next to an existing SD-WAN.

𝗖𝗵𝗲𝗰𝗸𝘀 𝗯𝗲𝗳𝗼𝗿𝗲 𝘆𝗼𝘂 𝗲𝗻𝗳𝗼𝗿𝗰𝗲
• Map what each device needs first (CISA's phased approach)
• Start permissive and log violations, then enforce
• List static-IP devices; they need the netmask change
• DHCP devices change at renewal, so plan for lease timing
• Check Zscaler's docs for your deployment mode

Which device on your flat VLAN worries you most?

Sources: Zscaler, "Zero Trust Inside: Device Segmentation for Branch, Factory and Campus", "Zero Trust Device Segmentation" data sheet, "Zero Trust Branch: An Architectural Deep Dive", and Zero Trust Branch blogs (Jan 28, Aug 2, Dec 3, 2026); CISA, "Microsegmentation in Zero Trust, Part One" (diagram based on them).

#ZeroTrust #Microsegmentation #Zscaler #NetworkSecurity #SASE
=====END=====

=====VIDEO=====
One hacked camera. Can it reach every laptop in your branch? How a "network of one" (/32 per device) forces every flow through a policy gateway, in 5:28 👇

00:00 One hacked camera
00:23 The flat branch
00:54 Why /32 works
01:21 Who is the gateway
01:45 How devices get /32
02:17 What decides
02:49 Unknown devices
03:13 The kill switch
03:34 Leaving the branch
04:14 Four checks
04:46 The whole path
05:10 The takeaway

Sources: Zscaler device segmentation blog, data sheet and Zero Trust Branch deep dive; CISA "Microsegmentation in Zero Trust, Part One" (diagram based on them).

#ZeroTrust #Microsegmentation #Zscaler #NetworkSecurity
=====END=====
