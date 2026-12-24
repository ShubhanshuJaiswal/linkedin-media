# "Login number 101 kills an idle session": how scripts should authenticate to Cisco Catalyst SD-WAN Manager
# (session cookie + XSRF vs JWT, session limits, API versioning). Cisco DevNet / network automation day. ~5 min.
# Sources: Cisco DevNet docs, Cisco Catalyst SD-WAN Manager API, Release 26.2: "Authentication" (session + JWT flows, 30 min idle,
# 24 h max, 100 concurrent sessions with LRU invalidation, JWT from 20.18.1, duration 1-604800 s default 1800, no JWT logout,
# /jwt/refresh does not extend the refresh token), "Getting Started" (/dataservice base, /dataservice/device, /logout),
# "Versioning and Deprecation" (feature-based versions in URL path, 2 major releases, sunset = breaking, 2 EMRs/yr from 26.1.1);
# Release 20.16 "Authentication" (same session limits); Cisco SD-WAN Cloud getting started guide, "Using Cisco APIs" (10/s gateway,
# 5/s SD-WAN Manager, not for continuous monitoring).
# Open-loop structure (house style since 2026-12-10).
# Layout for the "apiauth" visual (cx 0): x -6..6, y -2.4..3.0

ZONES = [{"x": -4.4, "y": 0.0, "w": 3.4, "h": 4.3, "color": "blue", "label": "WHO CALLS THE API"},
         {"x": 0.4, "y": 0.15, "w": 3.9, "h": 3.9, "color": "gold", "label": "CONTROLLER"},
         {"x": 4.6, "y": -0.4, "w": 3.2, "h": 2.6, "color": "teal", "label": "WAN EDGES"}]
NODES = [
 {"id": "ci", "label": "CI RUNNER", "kind": "runner", "x": -4.4, "y": 1.3},
 {"id": "py", "label": "PYTHON SCRIPT", "kind": "script", "x": -4.4, "y": 0.0},
 {"id": "noc", "label": "NOC ENGINEER", "kind": "user", "x": -4.4, "y": -1.3},
 {"id": "mgr", "label": "SD-WAN MANAGER", "kind": "mgr", "x": 0.4, "y": 1.05},
 {"id": "e1", "label": "BRANCH EDGE 1", "kind": "wedge", "x": 4.6, "y": 0.25},
 {"id": "e2", "label": "BRANCH EDGE 2", "kind": "wedge", "x": 4.6, "y": -1.05},
]
LINKS = [["ci", "mgr"], ["py", "mgr"], ["noc", "mgr"], ["mgr", "e1", "ctrl"], ["mgr", "e2", "ctrl"]]
G = {"zones": ZONES, "nodes": NODES, "links": LINKS}
# variant with a secret store in place of the CI runner's slot (design scenario: CI job + NOC on one Manager)
NODES2 = [{"id": "vault", "label": "SECRET STORE", "kind": "vault", "x": -4.4, "y": 1.3},
          {"id": "ci", "label": "CI JOB", "kind": "runner", "x": -4.4, "y": 0.0}] + [n for n in NODES if n["id"] in ("noc", "mgr", "e1", "e2")]
G2 = {"zones": ZONES, "nodes": NODES2, "links": [["vault", "ci"], ["ci", "mgr"], ["noc", "mgr"], ["mgr", "e1", "ctrl"], ["mgr", "e2", "ctrl"]]}

POOL = {"x": 0.4, "y": -0.75, "cols": 10, "rows": 2, "label": "SESSIONS: MAX 100"}
PY = ["py", [-1.9, 0.5], "mgr"]
PY2 = ["py", [-1.9, -0.2], [-1.2, 0.3], "mgr"]
CI = ["ci", [-1.9, 1.2], "mgr"]
TO_E1 = ["mgr", [2.6, 0.75], "e1"]
TO_E2 = ["mgr", [2.6, -0.2], "e2"]


def flows(*specs):
    return [{"path": p, "color": c, "at": a} for p, c, a in specs]


SCENES = [
 dict(id="hook1", visual="apiauth", params={**G, "flows": flows((PY, "coral", 0), (PY2, "coral", 0), (CI, "coral", 0)),
      "hl": {"mgr": 0, "py": 0}, "pool": {**POOL, "fill": [0, 2.2], "evict": 1, "evictLabel": "LEAST RECENTLY USED: GONE"},
      "tags": [["A NEW LOGIN ON EVERY CALL", "coral"]]},
      badge=None, bullets=[], q=[[2, 640, 470]], mech=[1, "LOG IN ONCE", 2.5],
      kw=["!longest-idle", "log in once", "!once", "reused", "!extra sessions"], lines=[
  "Past one hundred sessions, every new login ends the longest-idle one.",
  "So how should a script talk to S D-WAN Manager? One habit: log in once.",
  "Wait, once? For a job that makes hundreds of calls?",
  "Yes. One session or one token per job, reused for every call, then closed or left to expire.",
  "But where do all those extra sessions come from?",
 ]),
 dict(id="limits1", visual="apiauth", params={**G, "flows": flows((PY, "coral", 3), (PY2, "coral", 3)),
      "hl": {"mgr": 0}, "pool": {**POOL, "full": True, "evict": 2, "evictLabel": "INVALIDATED"},
      "tags": [["SESSION TABLE: FULL", "coral"]]},
      badge="THE SESSION RULES", warn=True, bullets=[(1, "30 min idle timeout"), (1, "24 h maximum"), (2, "Max 100: LRU invalidated")],
      q=[[4, 640, 470]], close=[0], kw=["API docs", "30 minutes", "least recently used", "!never logs out", "!on the wire"], lines=[
  "Straight from Cisco's S D-WAN Manager A P I docs.",
  "A session expires after thirty minutes without activity, and lives twenty-four hours at most.",
  "At most one hundred sessions can be active. A new one past that invalidates the least recently used session.",
  "So a script that logs in on every call and never logs out fills that table with unused sessions.",
  "So what does a clean session look like on the wire?",
 ]),
 dict(id="sess1", visual="api", params={"title": "SESSION LOGIN · RELEASE 19.2 AND LATER", "note": "Cisco SD-WAN Manager API docs",
      "lines": [["POST /j_security_check", 1], ["Content-Type: application/x-www-form-urlencoded", 1],
                ["!# body: j_username, j_password  ->  JSESSIONID cookie", 1], ["GET /dataservice/client/token", 2],
                ["!# response body = XSRF token", 2], ["*Cookie: JSESSIONID=<hash>", 3], ["*X-XSRF-TOKEN: <token>", 3], ["POST /logout", 4]]},
      badge="THREE CALLS", bullets=[], q=[[5, 1150, 470]], close=[0],
      kw=["DevNet docs", "j_security_check", "XSRF", "header", "/logout", "!leak"], lines=[
  "Three calls, straight from Cisco's DevNet docs.",
  "First, POST your j username and j password to j security check. You get back a J session I D cookie.",
  "Second, a GET to slash dataservice slash client slash token returns an X S R F token.",
  "Every call then sends the cookie, and POSTs also send the token as an X X S R F token header.",
  "When the job ends, a POST to slash logout closes the session.",
  "Simple. So why do scripts still leak sessions?",
 ]),
 dict(id="reuse1", visual="apiauth", params={**G, "flows": flows((PY, "teal", 2), (TO_E1, "teal", 2), (TO_E2, "teal", 2)),
      "hl": {"py": 0, "mgr": 2}, "pool": {**POOL, "label": "ONE JOB, ONE SESSION", "one": 1},
      "marks": [{"x": -1.9, "y": 0.95, "text": "LOGIN x1", "color": "teal", "at": 2}, {"x": -1.9, "y": -0.6, "text": "LOGOUT", "color": "gold", "at": 3}]},
      badge="ONE SESSION PER JOB", bullets=[(1, "Share one session"), (2, "Log out at the end")],
      q=[[4, 640, 470]], close=[0], kw=["!inside the loop", "same session", "once", "freed", "!cookies"], lines=[
  "Because the login sits inside the loop, not before it.",
  "Cisco's docs say it plainly: share one session for requests made one after another.",
  "So the job logs in once, makes every call on that cookie, and logs out at the end.",
  "One job, one slot, freed when it finishes.",
  "But S D-WAN Manager also offers a way in without cookies at all. What is it?",
 ]),
 dict(id="jwt1", visual="api", params={"title": "JWT LOGIN · FROM RELEASE 20.18.1", "note": "Cisco SD-WAN Manager API docs",
      "lines": [["*POST /jwt/login", 1], ["Content-Type: application/json", 1],
                ['{"username": "your_username", "password": "your_password", "duration": 1800}', 2],
                ["!# response: token, refresh, csrf, exp", 3], ["Authorization: Bearer <token>", 4], ["X-XSRF-TOKEN: <csrf>      # POST requests", 4]],
      "status": [["NO SEPARATE TOKEN CALL", 5, "teal"], ["DURATION: 1 TO 604800 S", 2, "gold"]]},
      badge="JWT", bullets=[], q=[[5, 1150, 520]], close=[0],
      kw=["JWT", "/jwt/login", "duration", "refresh token", "Bearer", "!simply better"], lines=[
  "J W T authentication, from release twenty point eighteen point one.",
  "A POST to slash J W T slash login, with a jay-son body.",
  "Username, password, and an optional duration: one second to seven days, default thirty minutes.",
  "The response carries an access token, a refresh token, and a C S R F value.",
  "Each call sends the token as a Bearer header, and POSTs add the C S R F value as an X X S R F token header.",
  "No separate token call, no cookie. So is J W T simply better?",
 ]),
 dict(id="catch1", visual="apiauth", params={**G2, "flows": flows((["ci", [-1.9, 0.5], "mgr"], "gold", 2)),
      "hl": {"mgr": 0, "vault": 3}, "marks": [{"x": 0.4, "y": 0.25, "text": "NO JWT LOGOUT", "color": "coral", "at": 0},
                                                {"x": -1.9, "y": 0.0, "text": "/jwt/refresh", "color": "gold", "at": 2}]},
      badge="THE CATCH", warn=True, bullets=[(1, "No logout: short expiry"), (2, "Refresh: new token pair"), (3, "Refresh token = secret")],
      q=[[4, 640, 470]], close=[0], kw=["!no", "short expiration", "/jwt/refresh", "secret store", "!which"], lines=[
  "It has one catch: there is no J W T logout.",
  "A token stays valid until it expires, so Cisco recommends short expiration times.",
  "A POST to slash J W T slash refresh, with the refresh token, returns a new token pair.",
  "It doesn't extend the refresh token itself, which lives far longer. Keep that one in a secret store.",
  "So which should a pipeline use, cookie or token?",
 ]),
 dict(id="design1", visual="apiauth", params={**G2, "flows": flows((["vault", "ci"], "gold", 1), (["ci", [-1.9, 0.5], "mgr"], "teal", 2),
      (TO_E1, "teal", 2), (TO_E2, "teal", 2)), "hl": {"ci": 0, "noc": 0, "vault": 1, "mgr": 2},
      "marks": [{"x": -1.9, "y": 1.0, "text": "SHORT JWT", "color": "teal", "at": 1}, {"x": -1.9, "y": -0.65, "text": "OLDER: 1 SESSION + LOGOUT", "color": "gold", "at": 3, "s": .26}],
      "tags": [["DESIGN SCENARIO: NIGHTLY JOB + NOC", "gold"]]},
      badge="DESIGN SCENARIO", bullets=[], q=[[4, 640, 470]], close=[0],
      kw=["nightly", "short duration", "runs out", "logs out", "!next upgrade"], lines=[
  "Picture a nightly C I job and a NOC team sharing one S D-WAN Manager.",
  "On twenty point eighteen point one or later, the job pulls credentials from the secret store and asks for a short-lived J W T.",
  "Every call carries that token, and when the job ends, the token simply runs out.",
  "On older releases, the same job uses one session, and always logs out.",
  "But a clean login doesn't protect you from the next upgrade. What does?",
 ]),
 dict(id="ver1", visual="api", params={"title": "API LIFECYCLE · RELEASE 26.2 DOCS", "note": "Versioning and Deprecation",
      "lines": [["version lives in the URL path (feature-based)", 1], ["path version changes only for backward-incompatible changes", 1],
                ["*deprecated: documented and maintained for 2 major releases", 2], ["*then sunset = a breaking change", 3],
                ["2 extended maintenance releases a year, from 26.1.1", 4]],
      "status": [["READ THE API CHANGELOG", 5, "gold"]]},
      badge="VERSIONS", bullets=[], q=[[5, 1150, 470]], close=[0],
      kw=["versioning", "URL path", "two major releases", "!breaking change", "twice a year", "!check"], lines=[
  "Cisco's versioning rules.",
  "Versions live in the U R L path, and change only for backward-incompatible changes.",
  "Deprecated A P Is are documented and maintained for two major releases.",
  "After that they're sunset, and Cisco calls a sunset a breaking change.",
  "From twenty six point one point one, there are two extended maintenance releases a year.",
  "So what should you check before your next script goes live?",
 ]),
 dict(id="checks1", visual="checklist", params={"items": ["No login in a loop", "Log out or expire", "XSRF on POSTs", "Read the changelog"], "top": 2.55, "gap": 1.08, "cz": 9.6},
      badge="FOUR CHECKS", warn=True, bullets=[], q=[[6, 1150, 420]], close=[0],
      kw=["Four checks", "loop", "logout", "XSRF", "deprecations", "rate limits", "!pattern"], lines=[
  "Four checks.",
  "One: no login inside a loop.",
  "Two: every session ends with a logout, and every token with a short expiry.",
  "Three: send the X S R F token on POSTs, with cookies or with J W T.",
  "Four: watch deprecations in the changelog. You get two major releases before a sunset.",
  "On cloud-delivered S D-WAN, add Cisco's rate limits: ten calls a second at the gateway, five from the Manager, and no continuous monitoring.",
  "Now look back at the path we took. Did you notice the pattern?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Log in once", "Reuse every call", "Close or expire", "Track versions"]},
      badge="THE WHOLE PATH", bullets=[], kw=["one path", "once", "Reuse", "expire", "versions"], close=[0], lines=[
  "It's one path, four steps.",
  "Log in once.",
  "Reuse that session, or that token, for every call.",
  "Close it, or let it expire, on purpose.",
  "And track the A P I versions your script depends on.",
 ]),
 dict(id="end1", visual="apiauth", params={**G, "flows": flows((PY, "teal", 0), (TO_E1, "teal", 0), (TO_E2, "teal", 0)),
      "hl": {"py": 0, "mgr": 1}, "pool": {**POOL, "label": "ONE JOB, ONE SESSION", "one": 0}, "tags": [["LOG IN ONCE", "teal"]]},
      badge="THE TAKEAWAY", bullets=[(1, "Log in once")], kw=["!longest-idle", "its own", "comments"], close=[1], lines=[
  "Past one hundred sessions, every new login ends the longest-idle one.",
  "So log in once, and the only session your script ends is its own.",
  "How do your scripts log in today? Tell me in the comments.",
 ]),
]

BLOG = {"title": "LOGIN 101 KILLS ONE", "subtitle": "SD-WAN Manager API: log in once, cookie or JWT",
        "before": "LOGIN PER CALL: table fills, LRU session invalidated", "after": "LOG IN ONCE: one session or a short JWT per job",
        "before_scene": "limits1", "after_scene": "end1",
        "credit": "Based on: Cisco SD-WAN Manager API docs (release 26.2), DevNet"}

CREDIT = "Based on: Cisco Catalyst SD-WAN Manager API docs, Authentication (release 26.2), Cisco DevNet"
CREDIT_SCENES = ["hook1", "limits1", "reuse1", "catch1", "design1", "end1"]

HOOK = {"tag": "SD-WAN API", "line1": "LOGIN NUMBER 101", "line2": "KILLS AN IDLE SESSION", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
