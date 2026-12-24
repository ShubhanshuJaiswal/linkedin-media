# IEEE ComSoc Technology Blog: outlines for 3 titles

Site rules: free, no paid content, no advertising, no generic pieces, no manual or tutorial style. SD-WAN/SASE is on its topic list. It asks for an outline and abstract first, with system-level block diagrams where possible. No word count given.
Style: analysis with numbered or headed sections, comparison tables, a conclusion and a reference list. Aim for 1,500-2,000 words.
AI: no written policy found. Two December 2026 posts openly disclose AI help, so disclose any used here too.
Release-specific facts below come from the blog's own posts. Recheck them in the vendor documents before drafting.

## 1. Why a Slowly Failing WAN Link Can Go Unnoticed for an Hour
- **Abstract:** application-aware routing reacts to averages. The averaging window decides how long voice stays on a link that is getting worse.
- **The arithmetic.** With Cisco's default timers, one probe a second, a 10-minute poll and a multiplier of 6 give a 60-minute window. Cisco puts convergence for slowly degrading circuits at 10 minutes to 1 hour.
- **Why not shrink the timers?** Fewer samples mean false alarms, and more probes cost device resources.
- **Measuring real traffic instead.** Loss from IPsec sequence numbers, latency from timestamps on sampled packets. Best-case switchover around 10 seconds, which is not a guarantee.
- **New trade-offs.** Both ends must support it, local queue drops can count as loss, and dampening delays the return.
- **Open question.** How should buyers compare products when each vendor measures differently? Table: probe-based against inline.
- Diagram: probe path and data path between two edges.
- [ADD: a real degradation you had to trace, and how it was found]
- Sources: Cisco Catalyst SD-WAN Policies Configuration Guide; Cisco Application-Aware Routing Deployment Guide; one non-Cisco vendor's document for balance.
- Useful blog link: the enhanced AAR post, for readers who want the timer table: https://network-enthusiast.blogspot.com/2026/12/cisco-sd-wan-enhanced-aar-leave-dying.html

## 2. Post-Quantum Keys Reach the Enterprise WAN: What It Changes in the Design
- **Abstract:** the algorithm is the easy part. The design question is who exchanges keys with whom.
- **Two models.** Keys passed through the controller, or edges negotiating directly with IKEv2.
- **What direct exchange changes.** Edges can keep refreshing keys during a controller outage, but every pair now holds negotiation state.
- **The algorithms.** ML-KEM-768 and ML-KEM-1024, alone or with a classical fallback. What larger key exchanges mean for packet size.
- **Migration.** Hardware support, reloads, and mixed networks where some sites cannot follow.
- **Who should move first.** Data that must stay secret for many years.
- Diagram: controller-relayed keys beside direct keys.
- [ADD: how long a hardware refresh takes in networks you have run]
- Sources: NIST FIPS 203; IETF work on ML-KEM in IKEv2; Cisco Catalyst SD-WAN Security Configuration Guide 26.x and release notes 26.2.x.
- Useful blog link: the controller-outage post, in the section on refreshing keys: https://network-enthusiast.blogspot.com/2026/12/cisco-sd-wan-262-what-happens-when-your.html
- Keep clear of the topic already sent to Packet Pushers. This piece is about keys, not outages.

## 3. The Smallest Switch Sets the Limit: Host-Route Scale in Campus EVPN
- **Abstract:** in symmetric IRB, a stretched subnet puts every host route on every leaf, so the smallest forwarding table caps the fabric.
- **Where the state comes from.** RFC 9135 behavior, shown with a simple count.
- **Approaches.** Smaller subnets, bigger switches, or slicing a subnet into internal prefixes served by anchors.
- **What slicing costs.** State moves to the anchors, and traffic follows leaf-to-anchor paths.
- **How solid is the claim?** The 100-fold reduction is a vendor model with even distribution, and the feature is not shipping yet: trials from January 2027, release planned for March/April 2027.
- **What standards still have to settle.** The proposal is an IETF draft.
- Diagram: full mesh beside anchors. Table: state per leaf in each approach.
- [ADD: a campus or data center where table size drove the hardware choice]
- Sources: RFC 9135; RFC 9136; the IETF BESS draft on L3-optimized IRB; Cisco Blogs, 23 November 2026.
- Useful blog link: the subnet-slicing post, for the step-by-step: https://network-enthusiast.blogspot.com/2026/12/evpn-subnet-slicing-why-your-smallest.html
