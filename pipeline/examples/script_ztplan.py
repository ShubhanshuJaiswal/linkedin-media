# "11 of 22 zero trust plans fell short on step one": NIST SP 800-207's first migration step (identify actors, incl.
# non-person entities such as service accounts) walked as a Zero Trust design scenario, pegged to GAO-27-108661 (Nov 18, 2026).
# Sources: GAO-27-108661 "Cybersecurity: Agencies Need to Fully Address Federal Guidance as They Refine Zero Trust Architecture Plans"
# (released Nov 18, 2026); NIST SP 800-207 "Zero Trust Architecture" (sections 3 and 7.3.1-7.3.7).
# Open-loop structure (house style since 2026-12-10).
# Layout for the "ztplan" visual (cx 0): x -6..6, y -2.4..3.0

ZONES = [{"x": -4.6, "y": -0.1, "w": 3.0, "h": 3.7, "color": "blue", "label": "SUBJECTS"},
         {"x": 2.7, "y": 2.05, "w": 6.4, "h": 1.0, "color": "gold", "label": "CONTROL PLANE"},
         {"x": 4.4, "y": -0.55, "w": 3.0, "h": 3.0, "color": "teal", "label": "RESOURCES"}]
NODES = [
 {"id": "user", "label": "HUMAN USER", "kind": "user", "x": -4.6, "y": 1.1},
 {"id": "adm", "label": "ADMIN", "kind": "admin", "x": -4.6, "y": -0.1},
 {"id": "npe", "label": "SERVICE ACCT", "kind": "npe", "x": -4.6, "y": -1.3},
 {"id": "inv", "label": "INVENTORY", "kind": "inv", "x": -1.7, "y": 2.05},
 {"id": "pe", "label": "POLICY ENGINE", "kind": "sse", "x": 1.2, "y": 2.05},
 {"id": "pa", "label": "POLICY ADMIN", "kind": "idp", "x": 4.25, "y": 2.05},
 {"id": "pep", "label": "PEP", "kind": "pep", "x": 0.9, "y": -0.45},
 {"id": "hr", "label": "HR APP", "kind": "app", "x": 4.4, "y": 0.25},
 {"id": "db", "label": "DATABASE", "kind": "app", "x": 4.4, "y": -1.35},
]
LINKS = [["user", "pep"], ["adm", "pep"], ["npe", "pep"], ["pep", "hr"], ["pep", "db"],
         ["inv", "pe", "ctrl"], ["pe", "pa", "ctrl"], ["pa", "pep", "ctrl"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}

U_HR = ["user", [-1.6, 0.6], "pep", "hr"]
A_DB = ["adm", "pep", "db"]
N_DB = ["npe", [-1.6, -1.1], "pep", "db"]
DECIDE = ["pep", [2.6, 0.9], "pa", "pe"]
FEED = ["inv", "pe"]


def flows(*specs):
    return [{"path": p, "color": c, "at": a} for p, c, a in specs]


SCENES = [
 dict(id="hook1", visual="ztplan", params={**G, "flows": flows((U_HR, "teal", 0), (N_DB, "coral", 0)),
      "hl": {"npe": 0, "pe": 1}, "marks": [{"x": -4.6, "y": -0.75, "text": "NOT ON THE LIST", "color": "coral", "at": 0, "s": .26}]},
      badge=None, bullets=[], q=[[2, 640, 470]], mech=[1, "KNOW EVERY SUBJECT", 2.5],
      kw=["fell short", "know every subject", "!what does that mean", "service accounts"], lines=[
  "Half the zero trust plans GAO checked fell short on step one.",
  "The fix has a simple name: know every subject.",
  "Wait, what does that mean? Aren't users already in the directory?",
  "Users, yes. But GAO found most of those plans documented users, and left out non-person entities, like service accounts.",
 ]),
 dict(id="gao1", visual="checklist", params={"items": ["22 plans checked", "Actors: 11 fully", "Actors: 11 partly", "All guidance: 5"], "top": 2.2, "gap": 1.08},
      badge="GAO-27-108661", bullets=[], q=[[4, 640, 300]],
      kw=["GAO", "twenty-two", "eleven", "five", "!why"], close=[0], lines=[
  "So who checked? The U S Government Accountability Office, in a report released November eighteenth.",
  "GAO compared twenty-two civilian agencies' zero trust plans with O M B and NIST guidance.",
  "On identifying actors, eleven fully addressed it, and eleven only partly.",
  "Across all the selected guidance, only five agencies fully addressed everything.",
  "So why does NIST put actors first, before any firewall or product?",
 ]),
 dict(id="why1", visual="ztplan", params={**G, "flows": flows((FEED, "gold", 2), (DECIDE, "gold", 1)), "hl": {"pe": 0, "inv": 2}},
      badge="WHO DECIDES", bullets=[], q=[[3, 640, 470]],
      kw=["policy engine", "final decision", "inventory", "!missing"], close=[0], lines=[
  "Because of one component: the policy engine.",
  "In NIST S P eight hundred dash two oh seven, the policy engine makes the final decision to grant access to a resource, for a given subject.",
  "And it decides with what it knows: your inventory of subjects, assets and workflows.",
  "So what happens when a subject is missing from that inventory?",
 ]),
 dict(id="miss1", visual="ztplan", params={**G, "flows": flows((N_DB, "coral", 0)), "hl": {"pe": 1}, "down": {"db": 1}, "downLabel": "DENIED",
      "marks": [{"x": -4.6, "y": -0.75, "text": "UNKNOWN", "color": "coral", "at": 0, "s": .26}], "tags": [["UNKNOWN SUBJECT", "coral"]]},
      badge="WHEN A SUBJECT IS MISSING", warn=True, bullets=[], q=[[4, 640, 470]],
      kw=["fails", "denies", "visibility", "!which subjects"], close=[0], lines=[
  "The workflow fails.",
  "NIST says incomplete knowledge is the usual cause of broken business processes: the engine denies requests it lacks the information to approve.",
  "And GAO warns that without documenting actors, agencies may lack full visibility into the human and non-person entities reaching their resources.",
  "So which subjects belong on the list?",
 ]),
 dict(id="who1", visual="ztplan", params={**G, "hl": {"user": 1, "npe": 2, "adm": 3}},
      badge="THREE KINDS OF SUBJECT", bullets=[], q=[[4, 640, 470]],
      kw=["Three kinds", "directory", "service accounts", "!privileged", "!what do they reach"], close=[0], lines=[
  "Three kinds.",
  "Human users, the ones your directory already knows.",
  "Non-person entities. GAO's definition includes service accounts, hardware devices, software applications, and even organizations.",
  "And privileged users, like developers and system administrators. NIST says they need extra scrutiny when roles are assigned, because legacy networks often gave them blanket access.",
  "So once you know who, what do they reach?",
 ]),
 dict(id="assets1", visual="ztplan", params={**G, "flows": flows((FEED, "gold", 2)), "hl": {"hr": 1, "db": 1, "inv": 2},
      "marks": [{"x": 4.75, "y": 0.74, "text": "CURRENT STATE", "color": "gold", "at": 3, "s": .24}]},
      badge="STEP 2: ASSETS", bullets=[], q=[[5, 640, 470]],
      kw=["assets", "configuration management", "current state", "cataloged", "!Where do you start"], close=[0], lines=[
  "Step two: identify assets.",
  "GAO notes this goes beyond keeping a list. It includes configuration management and monitoring.",
  "NIST explains why: the engine should be able to see an asset's current state when it decides.",
  "Even devices you don't own get cataloged, as well as you can.",
  "But you can't move everything at once. Where do you start?",
 ]),
 dict(id="start1", visual="ztplan", params={**G, "flows": flows((U_HR, "teal", 1), (N_DB, "gold", 4)), "hl": {"hr": 1, "npe": 4},
      "tags": [["ONE LOW-RISK WORKFLOW", "teal"]]},
      badge="STEP 3: ONE WORKFLOW", bullets=[], q=[[5, 640, 470]],
      kw=["low-risk", "whole organization", "limited set", "service account", "!without breaking it"], close=[0], lines=[
  "With one low-risk process.",
  "NIST suggests starting where a disruption won't hit the whole organization.",
  "An app used by a limited set of subjects is a better first pick than one everyone needs, like email.",
  "For that workflow, list what it touches: upstream identity systems, downstream logging, and every service account.",
  "There's that service account again. So how do you turn on policy without breaking it?",
 ]),
 dict(id="observe1", visual="ztplan", params={**G, "flows": flows((U_HR, "teal", 0), (A_DB, "teal", 0), (N_DB, "teal", 0), (FEED, "gold", 1)),
      "hl": {"pe": 1, "adm": 2},
      "marks": [{"x": 0.9, "y": 0.25, "text": "REPORT ONLY", "color": "gold", "at": 1, "s": .26},
                {"x": 0.9, "y": -1.2, "text": "NO MFA = DENY", "color": "coral", "at": 3, "s": .24}]},
      badge="STEP 4: OBSERVE FIRST", bullets=[], q=[[4, 640, 470]],
      kw=["watch", "reporting only", "admin accounts", "!MFA", "!what then"], close=[0], lines=[
  "You watch before you block.",
  "NIST describes an observation mode, reporting only: most requests are granted, and the logs are compared against the policy.",
  "That's how you find admin accounts denied access they need, or holding privileges they don't.",
  "Basic rules still apply from day one, like denying requests that fail M F A, or come from known attacker addresses.",
  "And when the logs look right, what then?",
 ]),
 dict(id="expand1", visual="ztplan", params={**G, "flows": flows((U_HR, "teal", 0), (A_DB, "teal", 0), (N_DB, "teal", 0)), "hl": {"inv": 3},
      "tags": [["STEADY OPERATION", "teal"]]},
      badge="STEP 5: EXPAND", bullets=[], q=[[4, 640, 470]],
      kw=["expand", "steady operation", "earlier", "inventory", "!rest of us"], close=[0], lines=[
  "You expand.",
  "Once the policy set is refined, NIST calls it steady operation: monitoring continues, policy changes slow down, and the next phase gets planned.",
  "Expansion was another gap. GAO found three agencies' plans only covered steps from earlier O M B guidance.",
  "And new devices, a major software update or a reorganization send you back to the inventory.",
  "So what does GAO's report tell the rest of us?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["List service accts", "Flag privileged", "Track asset state", "Name the owners"], "top": 2.2, "gap": 1.08},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[5, 1150, 420]],
      kw=["Four checks", "service accounts", "privileged", "configuration", "at all", "!pattern"], close=[0], lines=[
  "Four checks for any zero trust plan, including yours.",
  "One: list non-person entities, starting with service accounts.",
  "Two: flag privileged roles for extra scrutiny.",
  "Three: track asset configuration and state, not just a list.",
  "Four: name who runs the project. Five agencies' plans did not address roles and responsibilities at all.",
  "Notice the pattern in all four?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Know subjects", "Know assets", "Observe, then block", "Re-inventory"]},
      badge="KNOW, THEN DECIDE", bullets=[], kw=["knowing", "subjects", "assets", "Observe", "changes"], close=[0], lines=[
  "Every one is about knowing before deciding.",
  "Know your subjects, human and not.",
  "Know your assets, and their state.",
  "Observe first, then enforce.",
  "And go back to the inventory whenever things change.",
 ]),
 dict(id="end1", visual="ztplan", params={**G, "flows": flows((U_HR, "teal", 0), (A_DB, "teal", 0), (N_DB, "teal", 0), (FEED, "gold", 0)),
      "hl": {"npe": 0, "pe": 1}, "marks": [{"x": -4.6, "y": -0.75, "text": "KNOWN", "color": "teal", "at": 0, "s": .26}]},
      badge="THE TAKEAWAY", bullets=[], kw=["fell short", "doesn't know", "comments"], close=[1], lines=[
  "So why did half those plans fall short on step one?",
  "Because zero trust decides per subject, and a policy engine can't decide well about a subject it doesn't know exists.",
  "Which service account would surprise you if you listed them today? Tell me in the comments.",
 ]),
]

BLOG = {"title": "KNOW EVERY SUBJECT", "subtitle": "Step one: users, admins, service accounts",
        "before": "UNKNOWN SUBJECT: requests get denied", "after": "EVERY SUBJECT KNOWN: policy per subject",
        "before_scene": "miss1", "after_scene": "end1",
        "credit": "Based on: NIST SP 800-207 Zero Trust Architecture; GAO-27-108661"}

CREDIT = "Based on: NIST SP 800-207 \"Zero Trust Architecture\" (sec. 3, 7.3); GAO-27-108661 (Nov 18, 2026)"
CREDIT_SCENES = ["hook1", "why1", "miss1", "who1", "assets1", "start1", "observe1", "expand1", "end1"]

HOOK = {"tag": "GAO · ZERO TRUST", "line1": "11 OF 22 ZT PLANS", "line2": "FELL SHORT ON STEP 1", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
