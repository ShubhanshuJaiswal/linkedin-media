# 2026-12-13 (second set: DevNet, posted 2026-12-13) — LinkedIn posts

=====BLOG=====
Your virtual lab accepted the config. Will a real switch?

Since December 4, you can check that for free. Cisco DevNet added two physical-hardware sandboxes: a Catalyst 9300 on UADP 3.0 with SSH, NETCONF, RESTCONF and gNMI open, and a Catalyst 9200CX stack for Layer 2 behavior, stacking state and inline power. Each lab builds in a couple of minutes with its own AAA credentials, tested over SSH and RESTCONF before you get them.

𝗪𝗵𝘆 𝗿𝗲𝗮𝗹 𝗵𝗮𝗿𝗱𝘄𝗮𝗿𝗲 𝗺𝗮𝘁𝘁𝗲𝗿𝘀
The DevNet team says SDM templates and TCAM allocation are enforced on these labs, so configs a virtual switch accepts may fail on hardware.

𝗔 𝘀𝗶𝗺𝗽𝗹𝗲 𝗹𝗼𝗼𝗽: 𝘀𝗻𝗮𝗽𝘀𝗵𝗼𝘁, 𝗽𝘂𝘀𝗵, 𝗱𝗶𝗳𝗳
1. Snapshot: pyATS with Genie learns the features you name (for example interface and config) into a folder of parsed, structured files. That is your baseline.
2. Push: RESTCONF (RFC 8040). On IOS XE it is enabled with "ip http secure-server" and "restconf"; config paths live under /restconf/data and are described by YANG models.
3. Read back: GET the same path with "Accept: application/yang-data+json". Cisco's white paper uses /restconf/data/Cisco-IOS-XE-native:native/interface/Loopback: 200 returns data, 204 means success with no data.
4. Diff: learn again into a second folder, then "pyats diff before after". Plus lines were added, minus lines were removed. If anything moved that you didn't mean, stop before production.

𝗣𝗔𝗧𝗖𝗛 𝗼𝗿 𝗣𝗨𝗧?
RFC 8040: plain PATCH merges the message body with the target resource. PUT creates or replaces the target, so your body becomes the whole target. For one small change, PATCH. Send a PUT only when you mean to replace.

𝗦𝗮𝗻𝗱𝗯𝗼𝘅 𝗿𝘂𝗹𝗲𝘀 𝗳𝗿𝗼𝗺 𝗖𝗶𝘀𝗰𝗼
1. Leave the management interface and AAA configuration alone.
2. Give every object you create a recognizable prefix.
3. Nothing is saved when you finish.
4. So keep your work in version control.

Check the sandbox catalog and your platform's programmability guide before reusing any path or command.

Which change would you test first on real Catalyst hardware?

Sources: Cisco DevNet blog "Free Catalyst Switches. Real Ones." (Dec 4, 2026; diagram based on it); Cisco white paper "Catalyst Programmability and Automation"; RFC 8040 RESTCONF Protocol; Cisco DevNet blog "See changes with Genie" and the netdevops_demos genie-cli README.

#CiscoDevNet #NetworkAutomation #NetDevOps #RESTCONF #pyATS
=====END=====

=====VIDEO=====
Your virtual lab accepted the config. Will a real switch? Snapshot, push, diff on a free Catalyst 9300, step by step, in 5:06 👇

00:00 Lab OK, hardware?
00:22 Why hardware says no
00:50 The free Catalyst labs
01:33 Step 1: snapshot
01:59 Step 2: push (RESTCONF)
02:35 PATCH or PUT?
03:11 Step 3: read back
03:37 Step 4: diff
04:04 Four sandbox rules
04:26 The whole loop
04:44 The takeaway

Sources: Cisco DevNet blog "Free Catalyst Switches. Real Ones." (Dec 4, 2026; diagram based on it); Cisco white paper "Catalyst Programmability and Automation"; RFC 8040 RESTCONF Protocol; Cisco DevNet blog "See changes with Genie" and the netdevops_demos genie-cli README.

#CiscoDevNet #NetworkAutomation #NetDevOps #RESTCONF
=====END=====
