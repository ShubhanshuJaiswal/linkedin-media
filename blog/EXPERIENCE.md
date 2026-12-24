# The owner's own project experience (given by him on 2026-12-24)

The only source for first-person statements on the blog. This repo is public: no employer, customer, site, address or person names, ever.

Rules
- Use a fact only as written here, with the same role word. "Contributed", "supported" and "evaluated" must not become "led" or "built".
- Never add results, numbers, causes, dates, quotes or lessons he did not give. General advice is fine if it is clearly advice.
- One "From my own projects" paragraph per post, only when it truly fits. Label those posts "From My Projects".
- Do not mention proposals, tenders, deal outcomes, vendors under evaluation or anything about a customer's business.

| Topic | What he did | Facts that may be used |
|---|---|---|
| SD-WAN migration | Contributed: planning, validation, policy review, troubleshooting, operational readiness | About 220 sites into a new managed environment within two months. Cisco/Viptela |
| Zero trust branch | Supported migration and integration; investigated tunnels, NAT, routing, VRRP, TLOC extension | Two WAN links of about 20 and 100 Mbps, uneven traffic; traffic moved toward the larger link after a VRRP role change. Zscaler with Cisco SD-WAN |
| Data center | Designed and evaluated ACI components, segmentation, firewall and load balancer connectivity | Spine-leaf, tenants/VRFs, bridge domains, EPGs, contracts, L3Out |
| Private cloud | Developed the high-level design | New dedicated ACI fabric beside an existing network-centric one; flow discovery before restrictive segmentation; VMware VMs to OpenShift Virtualization |
| SD-WAN traffic engineering | Designed centralized control policies, regional hub preference, failover, application steering | OMP advertisement and withdrawal, TLOC preference, regional breakout |
| Azure Virtual WAN | Evaluated architecture; migration planning | BGP peering migration, route propagation, maintenance windows, ExpressRoute |
| Brownout detection | Developed the design, runbooks, validation worksheets, rollback requirements | Aruba EdgeConnect with Zscaler: down above 5% loss, up below 2%, 300 s rolling average, 5 s polling, latency unset |
| QoS | Designed classification, marking and WAN queuing; pilot and validation criteria | Central classification and marking, local egress queuing, CLI where the GUI is limited; NBAR, DSCP |
| WAN performance | Analyzed loss and utilization | Catalyst 8300, 1 Gbps WAN, about 850 Mbps observed in affected periods, IPsec overlay, possible microbursts |
| SD-WAN upgrades | Reviewed compatibility, platform limits, CLI templates, mixed versions | ISR routers, Catalyst SD-WAN Manager |
| Controller migration | Evaluated strategies; wrote workflow documentation | Organization name and certificate dependencies, bootstrap, Smart Account and PnP, virtual edges (Catalyst 8000V) in two data centers |
| WAN consolidation | Evaluated design; troubleshooting | Several 1 Gbps links onto a 10 Gbps service; public IP limits; physical, VLAN, transport and control-plane checks |

Article ideas not written yet: SD-WAN QoS (classify centrally, queue locally), regional hub failover policy with OMP, SD-WAN upgrade compatibility checklist,
moving several 1 Gbps links to 10 Gbps, new ACI fabric beside an old one, layer-by-layer troubleshooting of an SD-WAN control connection.
Done: brownout (2026-12-26), unequal links (2026-12-28), microbursts (2026-12-30), migration checklist (2027-01-02).
