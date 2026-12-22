# 2026-12-23 — LinkedIn posts (Shubhanshu Sharad Jaiswal)

=====BLOG=====
Every zero trust network starts with one question: who is asking? In a GAO review released November 18, half of the 22 civilian agency zero trust plans checked fell short on exactly that step.

𝗪𝗵𝗮𝘁 𝗚𝗔𝗢 𝗳𝗼𝘂𝗻𝗱
GAO compared 22 agencies' zero trust plans with OMB and NIST guidance. On "identify actors", 11 fully addressed it and 11 only partly. Most of the partial plans documented users, not non-person entities. Across all the selected guidance, only five agencies fully addressed everything. GAO made 40 recommendations to 17 agencies.

𝗦𝘁𝗲𝗽 𝗼𝗻𝗲 𝗼𝗳 𝗮 𝘇𝗲𝗿𝗼 𝘁𝗿𝘂𝘀𝘁 𝗻𝗲𝘁𝘄𝗼𝗿𝗸 𝗽𝗹𝗮𝗻
NIST SP 800-207 puts "identify actors" first for a reason: the policy engine makes the final decision to grant access to a resource for a given subject, and it can only use what it knows. NIST names incomplete knowledge as the most common reason for business process failures: the engine denies requests it lacks the information to approve.

𝗧𝗵𝗿𝗲𝗲 𝗸𝗶𝗻𝗱𝘀 𝗼𝗳 𝘀𝘂𝗯𝗷𝗲𝗰𝘁
• Human users, already in your directory
• Non-person entities. GAO's definition includes service accounts, hardware devices, software applications and organizations
• Privileged users such as developers and administrators. NIST asks for extra scrutiny when their roles are assigned, because legacy networks often gave them blanket access

𝗧𝗵𝗲 𝗿𝗲𝘀𝘁 𝗼𝗳 𝗡𝗜𝗦𝗧'𝘀 𝗽𝗮𝘁𝗵
• Assets: more than a list. GAO includes configuration management and monitoring
• One low-risk workflow first. For it, list upstream identity systems, downstream logging and every service account it uses
• Observation (reporting-only) mode: most requests granted, logs compared with policy. Basic rules such as denying failed MFA still apply
• Expand once policies are refined, and go back to the inventory when devices, software or the organization change

𝗙𝗼𝘂𝗿 𝗰𝗵𝗲𝗰𝗸𝘀 𝗳𝗼𝗿 𝘆𝗼𝘂𝗿 𝗽𝗹𝗮𝗻
1. List non-person entities, starting with service accounts
2. Flag privileged roles
3. Track asset configuration and state
4. Name who runs the project (five agency plans did not address roles and responsibilities at all)

A policy engine can't decide well about a subject it doesn't know exists.

How many service accounts are in your zero trust inventory today?

Sources: GAO-27-108661 "Cybersecurity: Agencies Need to Fully Address Federal Guidance as They Refine Zero Trust Architecture Plans" (released Nov 18, 2026); NIST SP 800-207 "Zero Trust Architecture", sections 3 and 7.3 (diagram based on them).

#ZeroTrust #NIST #NetworkSecurity #IdentitySecurity #Cybersecurity
=====END=====

=====VIDEO=====
Half the zero trust plans GAO checked fell short on step one. Does yours know every subject, including service accounts? NIST SP 800-207's path, in 5:26 👇

00:00 11 of 22 plans fell short
00:23 What GAO found
00:56 Why actors come first
01:21 When a subject is missing
01:49 Three kinds of subject
02:22 Step 2: assets
02:48 Step 3: one workflow
03:17 Step 4: observe first
03:48 Step 5: expand
04:21 Four checks
04:49 Know, then decide
05:04 The takeaway

Sources: GAO-27-108661 "Cybersecurity: Agencies Need to Fully Address Federal Guidance as They Refine Zero Trust Architecture Plans" (released Nov 18, 2026); NIST SP 800-207 "Zero Trust Architecture", sections 3 and 7.3 (diagram based on them).

#ZeroTrust #NIST #NetworkSecurity #IdentitySecurity
=====END=====
