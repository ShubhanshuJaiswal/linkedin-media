# "Your lab said OK. Hardware said no.": test a RESTCONF change on a real Catalyst 9300 (free DevNet sandbox, Dec 4, 2026)
# with a snapshot -> push -> read back -> diff loop. Cisco DevNet / network automation day. ~5 min.
# Sources: Cisco DevNet blog "Free Catalyst Switches. Real Ones." (Adrian Iliesiu, Dec 4, 2026);
# Cisco white paper "Catalyst Programmability and Automation" (RESTCONF enable CLI, Accept header, Loopback GET path, 200/204);
# RFC 8040 RESTCONF Protocol (sections 1.1.5, 3.4, 4.5 PUT, 4.6 PATCH);
# Cisco DevNet blog "See changes with Genie" (Hank Preston) + hpreston/netdevops_demos genie-cli-1 README (pyats learn / diff).
# Open-loop structure (house style since 2026-12-10).
# Layout for the "netdevops" visual (cx 0): x -6..6, y -2.4..3.0

ZONES = [{"x": -4.5, "y": 0.2, "w": 3.2, "h": 3.6, "color": "blue", "label": "LAPTOP / CI"},
         {"x": 0.3, "y": 1.75, "w": 3.4, "h": 1.15, "color": "gold", "label": "VIRTUAL LAB"},
         {"x": 0.3, "y": -0.95, "w": 3.4, "h": 2.6, "color": "teal", "label": "DEVNET SANDBOX"},
         {"x": 4.65, "y": -0.3, "w": 3.2, "h": 1.6, "color": "coral", "label": "PRODUCTION"}]
NODES = [
 {"id": "git", "label": "GIT REPO", "kind": "repo", "x": -4.5, "y": 1.1},
 {"id": "run", "label": "PYATS RUNNER", "kind": "runner", "x": -4.5, "y": -0.7},
 {"id": "virt", "label": "VIRTUAL SWITCH", "kind": "virt", "x": 0.3, "y": 1.65},
 {"id": "c93", "label": "CATALYST 9300", "kind": "hw", "x": 0.3, "y": -0.35},
 {"id": "c92", "label": "9200CX STACK", "kind": "hw", "x": 0.3, "y": -1.65},
 {"id": "prod", "label": "PROD SWITCHES", "kind": "prod", "x": 4.65, "y": -0.4},
]
LINKS = [["git", "run"], ["run", "virt"], ["run", "c93"], ["run", "c92"], ["c93", "prod", "ctrl"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}

TO_VIRT = ["run", [-2.0, 1.4], "virt"]
TO_HW = ["run", [-2.0, -0.5], "c93"]
BACK = ["c93", [-2.0, -0.95], "run"]
TO_PROD = ["c93", [2.6, -0.4], "prod"]


def flows(*specs):
    return [{"path": p, "color": c, "at": a} for p, c, a in specs]


SCENES = [
 dict(id="hook1", visual="netdevops", params={**G, "flows": flows((TO_VIRT, "teal", 0), (TO_HW, "coral", 0)),
      "hl": {"c93": 0, "virt": 0}, "tags": [["VIRTUAL SWITCH: ACCEPTED", "teal"], ["REAL HARDWARE: MAY FAIL", "coral"]]},
      badge=None, bullets=[], q=[[2, 640, 470]], mech=[1, "SNAPSHOT, PUSH, DIFF", 2.5],
      kw=["virtual lab", "snapshot, push, diff", "!what does that mean", "for free"], lines=[
  "Your virtual lab accepted the config. Will a real switch?",
  "There's a simple loop for that: snapshot, push, diff.",
  "Wait, what does that mean? And which real switch?",
  "You capture state, push one change through an A P I, and compare. And since December fourth, the switch can be a real Catalyst, for free.",
 ]),
 dict(id="why1", visual="netdevops", params={**G, "flows": flows((TO_HW, "coral", 1)), "hl": {"virt": 0, "c93": 1},
      "tags": [["SDM + TCAM ENFORCED", "coral"]]},
      badge="WHY HARDWARE SAYS NO", warn=True, bullets=[(1, "SDM templates enforced"), (1, "TCAM allocation enforced")],
      q=[[4, 640, 470]], kw=["reject", "SDM", "may fail", "production", "!what exactly"], close=[0], lines=[
  "First, why would a switch reject what a lab accepted?",
  "Cisco's DevNet team gives the reason: on the new physical sandboxes, S D M templates and T C A M allocation are enforced.",
  "So configs a virtual switch accepts may fail on hardware.",
  "Without hardware in the lab, the first switch to enforce those limits could be a production one.",
  "So what exactly did Cisco put online?",
 ]),
 dict(id="box1", visual="netdevops", params={**G, "hl": {"c93": 1, "c92": 2, "run": 3}},
      badge="DEC 4, 2026", bullets=[(1, "9300: NETCONF, RESTCONF, gNMI"), (2, "9200CX: L2, stack, PoE")],
      q=[[5, 640, 470]], kw=["Two physical", "UADP 3.0", "stack", "couple of minutes", "Privilege 15", "!first thing"], close=[0], lines=[
  "Two physical labs, in the free DevNet sandbox.",
  "A Catalyst ninety-three hundred on U A D P three point oh, with S S H, NET-conf, REST-conf and g N M I open. It can even run Docker images through I O x.",
  "And a Catalyst ninety-two hundred C X stack, for layer two behavior, stacking state and inline power.",
  "Each lab builds in a couple of minutes, with its own A A A credentials, already tested over S S H and REST-conf.",
  "Privilege 15, A P Is enabled.",
  "So you have a real switch. What's the first thing you do with it?",
 ]),
 dict(id="snap1", visual="cli", params={"title": "STEP 1 · SNAPSHOT", "note": "pyATS / Genie CLI, Cisco DevNet demo",
      "lines": [["!# capture known-good state before any change", 1], ["*pyats learn interface config --testbed-file testbed.yaml --output before", 2],
                ["!# one folder of parsed, structured files per feature", 3]]},
      badge="STEP 1: SNAPSHOT", bullets=[], q=[[4, 1150, 470]],
      kw=["Snapshot", "show commands", "learn", "baseline", "!push the change"], close=[0], lines=[
  "Snapshot it, before you touch anything.",
  "pie A T S, with its Genie library, logs in and runs show commands, just like you would.",
  "One learn command captures the features you name, like interface and config, into a folder.",
  "It parses the output into structured jay-son. That folder is your known-good baseline.",
  "Now, how do you push the change itself?",
 ]),
 dict(id="push1", visual="api", params={"title": "STEP 2 · PUSH", "note": "RFC 8040 · Cisco IOS XE",
      "lines": [["!! on the switch", 1], ["ip http secure-server", 1], ["restconf", 1], ["!", 2],
                ["*PATCH /restconf/data/Cisco-IOS-XE-native:native/interface/Loopback", 2], ["Content-Type: application/yang-data+json", 3]]},
      badge="STEP 2: PUSH", bullets=[], q=[[4, 1150, 470]],
      kw=["RESTCONF", "restconf", "/restconf/data", "YANG", "!one verb"], close=[0], lines=[
  "Through REST-conf, the H T T P based protocol from R F C eighty forty.",
  "On I O S X E you turn it on with two lines: ip http secure-server, and restconf.",
  "Every config path lives under slash restconf slash data, and a YANG model describes it. Cisco's example path is the Loopback list in the native model.",
  "The body goes as jay-son, with the matching yang-data content type.",
  "And here's where one verb matters more than any other. Which one?",
 ]),
 dict(id="verb1", visual="api", params={"title": "PATCH OR PUT?", "note": "RFC 8040, sections 4.5 and 4.6",
      "lines": [["*PATCH   merges the message-body with the target resource", 1], ["PUT     creates or replaces the target data resource", 2]],
      "status": [["PATCH: 200 OK / 204 No Content", 3, "teal"], ["PUT: 201 Created / 204 No Content", 3, "gold"]]},
      badge="ONE VERB", warn=True, bullets=[],
      q=[[5, 1150, 470]], kw=["PATCH or PUT", "merges", "replaces", "status code", "whole target", "!enough"], close=[0], lines=[
  "PATCH or PUT.",
  "R F C eighty forty says plain PATCH merges your message body with the target resource.",
  "PUT creates or replaces the target. Replace means your body becomes the whole target, not just the part you edited.",
  "Either way, success comes back as a status code. Two hundred or two oh four for PATCH, two oh one or two oh four for PUT.",
  "So one small change is a PATCH. A PUT replaces the whole target, so send one only when you mean it.",
  "But is a success code enough?",
 ]),
 dict(id="read1", visual="api", params={"title": "STEP 3 · READ BACK", "note": "Cisco Catalyst programmability white paper",
      "lines": [["*GET /restconf/data/Cisco-IOS-XE-native:native/interface/Loopback", 1], ["Accept: application/yang-data+json", 1]],
      "status": [["200: data returned as JSON", 2, "teal"], ["204: success, no data", 2, "gold"]]},
      badge="STEP 3: READ BACK", bullets=[], q=[[4, 1150, 470]],
      kw=["read it back", "GET", "200", "accepted", "!what else moved"], close=[0], lines=[
  "Not on its own. So read it back.",
  "Send a GET to the same path, with the Accept header set to application yang-data plus jay-son.",
  "In Cisco's example, a two hundred returns the data, and a two oh four means success with no data.",
  "Now you know the switch accepted your change, and stored what you meant.",
  "But one path can't tell you what else moved. What can?",
 ]),
 dict(id="diff1", visual="cli", params={"title": "STEP 4 · DIFF", "note": "pyATS / Genie CLI, Cisco DevNet demo",
      "lines": [["pyats learn interface config --testbed-file testbed.yaml --output after", 1], ["*pyats diff before after --output diffs", 1],
                ["!# + added   - removed", 2]]},
      badge="STEP 4: DIFF", bullets=[], q=[[4, 1150, 470]],
      kw=["diff", "second folder", "plus", "you stop", "!rules"], close=[0], lines=[
  "The diff.",
  "Run the same learn into a second folder, then pie A T S diff the two.",
  "In the diff files, lines with a plus were added, and lines with a minus were removed.",
  "If the only change is the one you meant, the loop is clean. If anything else moved, you stop, before production ever sees it.",
  "But this sandbox has a few rules of its own. What are they?",
 ]),
 dict(id="rules1", visual="checklist", params={"items": ["Hands off mgmt + AAA", "Prefix your objects", "Nothing persists", "Keep it in Git"], "top": 2.55, "gap": 1.08, "cz": 9.6},
      badge="FOUR SANDBOX RULES", warn=True, bullets=[], q=[[5, 1150, 420]],
      kw=["Four", "AAA", "prefix", "nothing", "version control", "!pattern"], close=[0], lines=[
  "Four, from Cisco's own sandbox notes.",
  "One: leave the management interface and A A A configuration alone.",
  "Two: give every object you create a recognizable prefix.",
  "Three: nothing is saved when you finish.",
  "Four: so keep your work in version control.",
  "Now look back at the steps. Did you spot the pattern?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Snapshot: learn", "Push: PATCH", "Read back: GET", "Diff: before/after"]},
      badge="THE WHOLE LOOP", bullets=[], kw=["one loop", "Snapshot", "Push", "Read back", "Diff"], close=[0], lines=[
  "It's one loop, four steps.",
  "Snapshot: pie A T S learn, into a baseline folder.",
  "Push: a REST-conf PATCH, so you merge instead of replace.",
  "Read back: a GET on the same path.",
  "Diff: before against after, and only then production.",
 ]),
 dict(id="end1", visual="netdevops", params={**G, "flows": flows((TO_HW, "teal", 0), (BACK, "gold", 0), (TO_PROD, "teal", 1)),
      "hl": {"c93": 0, "prod": 1}, "tags": [["TESTED ON REAL HARDWARE", "teal"]]},
      badge="THE TAKEAWAY", bullets=[(1, "Snapshot, push, diff")], kw=["virtual lab", "real Catalyst", "comments"], close=[1], lines=[
  "So, your virtual lab accepted the config. Will a real switch?",
  "Now you can find out on a real Catalyst, with snapshot, push, diff, before your production switch answers for you.",
  "Which change would you test first on real hardware? Tell me in the comments.",
 ]),
]

BLOG = {"title": "LAB SAID OK. HARDWARE?", "subtitle": "Snapshot, push, diff on a real Catalyst 9300",
        "before": "VIRTUAL LAB: accepts what hardware may not", "after": "REAL 9300: snapshot, push, read back, diff",
        "before_scene": "why1", "after_scene": "end1",
        "credit": "Based on: Free Catalyst Switches. Real Ones., Cisco DevNet blog; RFC 8040"}

CREDIT = "Based on: \"Free Catalyst Switches. Real Ones.\", Cisco DevNet blog (Dec 4, 2026)"
CREDIT_SCENES = ["hook1", "why1", "box1", "end1"]

HOOK = {"tag": "DEVNET SANDBOX", "line1": "LAB SAID OK.", "line2": "HARDWARE SAID NO.", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
