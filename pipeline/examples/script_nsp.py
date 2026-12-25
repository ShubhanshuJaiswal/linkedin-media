# "PaaS firewalls guard inbound, not outbound": Azure Network Security Perimeter (NSP) as an Azure design scenario,
# pegged to the GA of service tags in NSP inbound access rules (Azure update AZ583641, Dec 17, 2026).
# Sources: Microsoft Learn "What is a network security perimeter?" (concepts, updated 2026-11-09), "Transition to a network
# security perimeter in Azure" (access modes + behaviour table), "Configure service tags for network security perimeter",
# "Quickstart: Create a network security perimeter - Azure CLI", ARM template reference accessRules, Azure update AZ583641.
# Open-loop structure: hook -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the new "nsp" visual (cx 0): x -6..6, y -1.8..2.6.

ZONES = [{"x": 0.2, "y": 0.5, "w": 5.8, "h": 5.3, "color": "teal", "label": "PERIMETER (NSP)"}]
NODES = [
 {"id": "kv", "label": "KEY VAULT", "kind": "paas", "x": -1.25, "y": 1.75},
 {"id": "sto", "label": "STORAGE", "kind": "paas", "x": -1.25, "y": -1.15},
 {"id": "prof", "label": "PROFILE", "kind": "prof", "x": 1.65, "y": 2.6},
 {"id": "logs", "label": "LOG WORKSPACE", "kind": "logw", "x": 1.65, "y": 0.5},
 {"id": "cidr", "label": "APP CIDR", "kind": "user", "x": -4.85, "y": 2.2},
 {"id": "stag", "label": "SERVICE TAG", "kind": "stag", "x": -4.85, "y": 0.55},
 {"id": "plink", "label": "PRIVATE LINK", "kind": "plink", "x": -4.85, "y": -1.1},
 {"id": "fqdn", "label": "ALLOWED FQDN", "kind": "ext", "x": 4.85, "y": 1.75},
 {"id": "other", "label": "ANY HOST", "kind": "inet", "x": 4.85, "y": -1.15},
]
LINKS = [["cidr", "kv"], ["stag", "kv"], ["plink", "sto"], ["kv", "sto", "ctrl"], ["prof", "kv", "ctrl"], ["kv", "logs", "ctrl"],
         ["kv", "fqdn"], ["sto", "other"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}
IN_OK = ["cidr", "kv"]
TAG_IN = ["stag", "kv"]
PL = ["plink", "sto"]
INTRA = ["kv", "sto"]
OUT_OK = ["kv", [3.2, 1.75], "fqdn"]
OUT_BAD = ["sto", [3.2, -1.15], "other"]
LOG = ["kv", "logs"]
CREDIT_TXT = "Based on: What is a network security perimeter? and Transition to a network security perimeter, Microsoft Learn"

SCENES = [
 dict(id="hook1", visual="nsp", params={**G, "zones": [{**ZONES[0], "at": 3}], "flows": [{"path": OUT_BAD, "color": "coral", "at": 0},
      {"path": IN_OK, "color": "teal", "at": 0}], "hl": {"sto": 0, "other": 1},
      "marks": [{"x": 4.85, "y": -1.9, "text": "OUTBOUND: ALLOWED", "color": "coral", "at": 0, "s": .26}]},
      badge=None, bullets=[], q=[[2, 1195, 130]], mech=[1, "LEARN, THEN LOCK", 2.5],
      kw=["what leaves", "learn, then lock", "!Lock what", "both directions", "how open"], lines=[
  "Your Azure storage firewall checks who comes in, not what leaves.",
  "The fix has a name: learn, then lock.",
  "Wait. Lock what, exactly?",
  "A perimeter around your platform services, in both directions.",
  "But first, how open are they today?",
 ]),
 dict(id="today1", visual="nsp", params={**G, "zones": [], "flows": [{"path": IN_OK, "color": "teal", "at": 1}, {"path": OUT_BAD, "color": "coral", "at": 2},
      {"path": OUT_OK, "color": "coral", "at": 3}], "hl": {"kv": 1, "other": 2, "fqdn": 3},
      "marks": [{"x": -1.25, "y": 2.5, "text": "RESOURCE RULES", "color": "teal", "at": 1, "s": .24},
                {"x": 4.85, "y": -1.9, "text": "ALLOWED", "color": "coral", "at": 2, "s": .26},
                {"x": 4.85, "y": 2.5, "text": "STILL ALLOWED", "color": "coral", "at": 3, "s": .24}]},
      badge="NO PERIMETER", warn=True, bullets=[], q=[[4, 1195, 130]], close=[0],
      kw=["Microsoft's own table", "own firewall rules", "!allowed", "!still allowed", "actually add"], lines=[
  "Pretty open, by Microsoft's own table.",
  "With public network access enabled, inbound follows the resource's own firewall rules.",
  "And outbound? The table just says: allowed.",
  "Even with public access disabled, outbound is still allowed.",
  "So what does a perimeter actually add?",
 ]),
 dict(id="what1", visual="nsp", params={**G, "zones": [{**ZONES[0], "at": 1}], "flows": [{"path": INTRA, "color": "teal", "at": 3}],
      "hl": {"kv": 2, "sto": 2}, "down": {"cidr": 5, "other": 5}, "downLabel": "NO RULE",
      "marks": [{"x": -0.35, "y": 0.3, "text": "INTRA: ALLOWED", "color": "teal", "at": 4, "s": .24}]},
      badge="A BOUNDARY", bullets=[], q=[[6, 1195, 130]], close=[1],
      kw=["platform services", "outside your virtual networks", "generally available", "Azure Government", "freely", "!explicit allow rule", "allow rule"], lines=[
  "It adds a boundary around your platform services.",
  "The ones you deploy outside your virtual networks.",
  "Storage, Key Vault, Event Hubs, Service Bus and Azure Monitor are generally available members.",
  "In Azure Government, Storage and Key Vault are generally available too.",
  "Inside the boundary, members talk to each other freely.",
  "Public traffic in or out needs an explicit allow rule.",
  "So what does an allow rule look like?",
 ]),
 dict(id="rules1", visual="nsp", params={**G, "flows": [{"path": IN_OK, "color": "teal", "at": 2}, {"path": OUT_OK, "color": "gold", "at": 3}],
      "hl": {"prof": 1, "cidr": 2, "fqdn": 3},
      "marks": [{"x": -4.85, "y": 2.95, "text": "IP / SUBSCRIPTION / TAG", "color": "teal", "at": 2, "s": .22},
                {"x": 4.85, "y": 2.5, "text": "FQDN ONLY", "color": "gold", "at": 3, "s": .24},
                {"x": 1.65, "y": 3.3, "text": "200 IN + 200 OUT", "color": "gold", "at": 4, "s": .22}]},
      badge="THE PROFILE", bullets=[], q=[[5, 1195, 130]], close=[0],
      kw=["profile", "set of rules", "service tags", "fully qualified domain names", "hard limit", "!just changed"], lines=[
  "It lives in a profile.",
  "A profile is a set of access rules that you attach to resources.",
  "Inbound rules match I P ranges, subscriptions, or service tags.",
  "Outbound rules match fully qualified domain names.",
  "Each profile takes up to two hundred inbound and two hundred outbound rule elements. That's a hard limit.",
  "And one of those rule types just changed. Which one?",
 ]),
 dict(id="tags1", visual="nsp", params={**G, "flows": [{"path": TAG_IN, "color": "teal", "at": 1}], "hl": {"stag": 1, "kv": 2, "sto": 4},
      "marks": [{"x": -4.85, "y": 1.3, "text": "GA: DEC 17, 2026", "color": "teal", "at": 1, "s": .24},
                {"x": -1.25, "y": -1.9, "text": "NO TAGS INBOUND", "color": "coral", "at": 4, "s": .22}]},
      badge="NEW: DEC 17, 2026", bullets=[], q=[[5, 1195, 130]], close=[1],
      kw=["Service tags", "December 17", "keeps it current", "!multitenant traffic", "narrowest tag", "!right away"], lines=[
  "Service tags.",
  "On December seventeenth, service tags in inbound rules became generally available.",
  "Instead of chasing a service's changing I P list, you name the tag, and Azure keeps it current.",
  "But Microsoft warns a tag can cover multitenant traffic, not just yours.",
  "So pick the narrowest tag, prefer a regional one, and know that Storage doesn't take tags inbound.",
  "You've written the rules. So do you switch them on right away?",
 ]),
 dict(id="trans1", visual="nsp", params={**G, "flows": [{"path": IN_OK, "color": "teal", "at": 3}, {"path": OUT_BAD, "color": "gold", "at": 4}],
      "hl": {"prof": 3, "kv": 4},
      "marks": [{"x": 1.65, "y": 3.7, "text": "MODE: TRANSITION", "color": "gold", "at": 1, "s": .26},
                {"x": 4.85, "y": -1.9, "text": "FALLBACK", "color": "gold", "at": 4, "s": .26}]},
      badge="STEP 1: LEARN", bullets=[], q=[[5, 1195, 130]], close=[0],
      kw=["No", "transition mode", "before you ever enforce", "checked first", "old firewall rules", "!break later"], lines=[
  "No. You start in transition mode.",
  "It's the default, and it used to be called learning mode.",
  "Microsoft recommends it before you ever enforce.",
  "The perimeter's rules are checked first.",
  "If nothing matches, the resource's old firewall rules can still approve the connection.",
  "Nothing breaks. But how do you know what would break later?",
 ]),
 dict(id="logs1", visual="nsp", params={**G, "flows": [{"path": LOG, "color": "gold", "at": 1}, {"path": IN_OK, "color": "teal", "at": 1},
      {"path": OUT_BAD, "color": "coral", "at": 2}], "hl": {"logs": 1, "other": 2},
      "marks": [{"x": 1.65, "y": -0.2, "text": "SAME PERIMETER", "color": "gold", "at": 3, "s": .24},
                {"x": 4.85, "y": -1.9, "text": "UNWANTED?", "color": "coral", "at": 2, "s": .26}]},
      badge="READ THE LOGS", bullets=[], q=[[4, 1195, 130]], close=[0],
      kw=["logs", "old config", "missing rules", "same perimeter", "!when you lock"], lines=[
  "The logs tell you.",
  "Turn on diagnostic logs, and each connection shows whether the perimeter or the old config approved it.",
  "Microsoft says to hunt for three things: missing rules, missing members, and connections you never wanted.",
  "Send the resource logs to a workspace in the same perimeter.",
  "Once the logs are clean, what changes when you lock it?",
 ]),
 dict(id="enf1", visual="nsp", params={**G, "flows": [{"path": IN_OK, "color": "teal", "at": 1}, {"path": OUT_OK, "color": "teal", "at": 1},
      {"path": INTRA, "color": "teal", "at": 1}], "hl": {"kv": 1}, "down": {"other": 2}, "downLabel": "DENIED",
      "marks": [{"x": 1.65, "y": 3.7, "text": "MODE: ENFORCED", "color": "teal", "at": 1, "s": .26}]},
      badge="STEP 2: LOCK", bullets=[], q=[[4, 1195, 130]], close=[0],
      kw=["stops", "Enforced mode", "!Denied", "managed identity", "!private endpoints"], lines=[
  "Everything that isn't allowed stops.",
  "Enforced mode denies all traffic except inside the perimeter, unless an allow rule matches.",
  "Outbound to a host with no rule? Denied.",
  "Trusted service access isn't supported here, and members need a managed identity for perimeter access.",
  "So does that cut off your private endpoints?",
 ]),
 dict(id="pl1", visual="nsp", params={**G, "flows": [{"path": PL, "color": "blue", "at": 1}, {"path": IN_OK, "color": "teal", "at": 0}],
      "hl": {"plink": 1, "sto": 2}, "down": {"other": 0}, "downLabel": "DENIED",
      "marks": [{"x": -4.85, "y": -1.85, "text": "NOT AFFECTED", "color": "blue", "at": 1, "s": .24},
                {"x": -1.25, "y": -1.9, "text": "SecuredByPerimeter", "color": "gold", "at": 2, "s": .22}]},
      badge="PRIVATE LINK", bullets=[], q=[[4, 1195, 130]], close=[0],
      kw=["isn't affected", "SecuredByPerimeter", "before it joins", "!before you enforce"], lines=[
  "No. Private Link traffic isn't affected by the perimeter.",
  "And public network access gets a third setting: secured by perimeter.",
  "Set at creation, it locks a resource down even before it joins a perimeter.",
  "Then only Private Link gets in. So how do you make the switch, and what should you check before you enforce?",
 ]),
 dict(id="cli1", visual="cli", params={"title": "AZURE CLI · NSP ASSOCIATION", "note": "Quickstart: Create a network security perimeter - Azure CLI, Microsoft Learn", "lines": [
      ["*az network perimeter association create \\", 1],
      ["    --perimeter-name network-security-perimeter \\", 1],
      ["    --access-mode Learning \\", 1],
      ["    --private-link-resource \"{id:<PaaSArmId>}\" \\", 1],
      ["    --profile \"{id:<networkSecurityPerimeterProfileId>}\"", 1],
      ["! same command, then: --access-mode Enforced", 2]]},
      badge="THE SWITCH", bullets=[], q=[[3, 1195, 130]], close=[0],
      kw=["one association", "Learning", "Enforced", "!What bites"], lines=[
  "In the Azure C L I, it's one association per resource.",
  "Microsoft's quickstart creates it with access mode Learning, the old name for transition.",
  "Then the same command with access mode Enforced turns the lock.",
  "Simple enough. So what bites people?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["SAS tokens", "Azure Backup", "Sentinel workspace", "Preview members"]},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]], close=[0],
      kw=["Four checks", "!SAS tokens", "!Azure Backup", "!Sentinel", "!preview", "the order"], lines=[
  "Four checks.",
  "One: S A S tokens are rejected inside the perimeter and on subscription rules.",
  "Two: Azure Backup doesn't support perimeter-enabled storage accounts.",
  "Three: Sentinel-enabled Log Analytics workspaces aren't supported, and turning it on disables analytic rules.",
  "Four: S Q L Database and Cosmos D B are still in preview, with no S L A.",
  "Now step back. Did you notice the order we went in?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["See what's open", "Draw the line", "Write the rules", "Learn, then lock"]},
      badge="THE WHOLE PATH", bullets=[], close=[0], kw=["open to locked", "outbound", "perimeter", "domains", "enforced"], lines=[
  "We followed one storage account from open to locked.",
  "See what's open: outbound is allowed by default.",
  "Draw the line: a perimeter with members.",
  "Write the rules: ranges, subscriptions, tags, and domains.",
  "Then learn, then lock: transition, logs, enforced.",
 ]),
 dict(id="end1", visual="nsp", params={**G, "flows": [{"path": IN_OK, "color": "teal", "at": 0}, {"path": OUT_OK, "color": "teal", "at": 0}],
      "hl": {"sto": 0, "kv": 1}, "down": {"other": 0}, "downLabel": "DENIED",
      "marks": [{"x": 1.65, "y": 3.7, "text": "LOCKED", "color": "teal", "at": 0, "s": .26}]},
      badge="THE TAKEAWAY", bullets=[], close=[1], kw=["what leaves", "then lock it", "comments"], lines=[
  "So how do you control what leaves your storage account?",
  "Put it in a perimeter, learn from the logs, then lock it.",
  "Which Azure service would you put in a perimeter first? Tell me in the comments.",
 ]),
]

BLOG = {"title": "LEARN, THEN LOCK", "subtitle": "Azure Network Security Perimeter",
        "before": "NO PERIMETER: outbound allowed", "after": "ENFORCED: only allow rules pass",
        "before_scene": "today1", "after_scene": "enf1",
        "credit": "Based on: What is a network security perimeter? + Transition docs, Microsoft Learn"}

CREDIT = CREDIT_TXT
CREDIT_SCENES = ["hook1", "today1", "what1", "rules1", "tags1", "trans1", "logs1", "enf1", "pl1", "end1"]

HOOK = {"tag": "AZURE · PAAS", "line1": "PAAS FIREWALLS GUARD", "line2": "INBOUND. NOT OUTBOUND.", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
