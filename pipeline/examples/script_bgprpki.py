# "RPKI said invalid. 1,000+ sites hijacked.": BGP route origin validation (RPKI ROV) as a routing design scenario,
# pegged to the forged-origin /24 hijack of bitcoin mining pool traffic (Braiins alert Nov 25, 2026; Ipregistry analysis Dec 2, 2026).
# Sources: Braiins security alert as reported by Tech Times (Nov 26, 2026); Ipregistry blog "Bitcoin mining pool forged-origin BGP
# hijack" (Dec 2, 2026; RIPE RIS / RouteViews data); RFC 6811 BGP Prefix Origin Validation; RFC 9319 (BCP 185) The Use of maxLength
# in the RPKI; RFC 10102 (BCP 250, Nov 2026); Cisco white paper 217020 Understand BGP RPKI With XR7 Cisco8000; NLNOG BGP Filter Guide
# "Rejecting RPKI Invalid BGP Routes".
# Open-loop structure: hook -> named mechanism -> "?" beat -> loop chain -> recap -> close.
# Layout for the new "bgprpki" visual (cx 0): x -6..6, y -1.9..3.0.

NODES = [
 {"id": "hij", "label": "FORGED /24", "kind": "hij", "x": -4.6, "y": 2.45},
 {"id": "fake", "label": "FAKE POOL", "kind": "fakep", "x": -4.6, "y": 0.3},
 {"id": "tb", "label": "NO-ROV TRANSIT", "kind": "nrov", "x": -1.55, "y": 1.2},
 {"id": "ta", "label": "ROV TRANSIT", "kind": "rov", "x": 1.55, "y": 1.2},
 {"id": "roa", "label": "ROA /20 MAX 20", "kind": "roa", "x": 4.6, "y": 2.45},
 {"id": "pool", "label": "REAL POOL /20", "kind": "pool", "x": 4.6, "y": 0.3},
 {"id": "mine", "label": "MINING SITES", "kind": "miner", "x": 0.0, "y": -1.2},
]
LINKS = [["hij", "fake"], ["hij", "tb"], ["hij", "ta"], ["tb", "ta"], ["tb", "mine"], ["ta", "mine"], ["ta", "pool"], ["roa", "pool", "ctrl"]]
G = {"nodes": NODES, "links": LINKS}
ANN_BAD = ["hij", "tb", "mine"]          # forged /24 announcement spreading through a network that does not drop invalids
ANN_DROP = ["hij", [-1.5, 2.25], "ta"]   # same announcement reaching a network that drops invalids
HIJ = ["mine", "tb", "fake"]             # miners' traffic following the /24 to the fake pool
GOOD = ["mine", "ta", "pool"]            # traffic following the real /20
def M(x, y, text, color, at, s=.27): return {"x": x, "y": y, "text": text, "color": color, "at": at, "s": round(s * 1.3, 3)}
CREDIT_TXT = "Based on: RFC 6811 and RFC 9319 (IETF); route data per Ipregistry analysis of public BGP archives"

SCENES = [
 dict(id="hook1", visual="bgprpki", params={**G, "flows": [{"path": ANN_BAD, "color": "coral", "at": 0}, {"path": HIJ, "color": "coral", "at": 0},
      {"path": GOOD, "color": "teal", "at": 0}], "hl": {"hij": 0, "fake": 0},
      "marks": [M(-1.55, 1.95, "/24 INVALID", "coral", 0), M(1.55, 1.95, "/20 VALID", "teal", 0)]},
      badge=None, bullets=[], q=[[3, 400, 540]], mech=[2, "SIGN TIGHT, DROP INVALID", 2.5],
      kw=["!invalid", "anyway", "drop invalid", "who let it through", "announced"], lines=[
  "R P K I marked this route invalid.",
  "Over a thousand mining sites followed it anyway.",
  "The fix has a name: sign tight, drop invalid.",
  "Wait. If the route was invalid, who let it through?",
  "Start with what the attacker announced.",
 ]),
 dict(id="attack1", visual="checklist", params={"items": ["Disclosed Nov 25", "1,050-1,600 sites", "/24 inside a /20", "Real origin AS"]},
      badge="NOVEMBER 2026", warn=True, bullets=[], q=[[5, 1150, 420]], close=[0],
      kw=["forged", "Braiins", "November 20", "!inside", "real owner", "!beat"], lines=[
  "A forged, more specific route.",
  "Mining pool operator Braiins disclosed the campaign on November twenty-fifth.",
  "On November twentieth, four episodes each pulled one thousand fifty to sixteen hundred sites, for six to forty-nine minutes.",
  "The attacker announced a slash twenty-four inside the provider's slash twenty.",
  "And the forged path ended with the real owner's A S number, so the origin looked right.",
  "So why does a smaller block beat the real one?",
 ]),
 dict(id="lpm1", visual="bgprpki", params={**G, "flows": [{"path": ANN_BAD, "color": "coral", "at": 1}, {"path": HIJ, "color": "coral", "at": 2}],
      "hl": {"mine": 1, "fake": 3},
      "marks": [M(0.0, -1.95, "LONGEST MATCH: /24", "coral", 1), M(-4.6, -0.45, "ANY PASSWORD OK", "coral", 3),
                M(4.6, -0.45, "DNS UNCHANGED", "gold", 2)]},
      badge="LONGEST MATCH WINS", warn=True, bullets=[], q=[[5, 400, 540]], close=[0],
      kw=["most specific", "longest match", "DNS", "any username", "Stratum V1", "!actually check"], lines=[
  "Because routers forward on the most specific route they have.",
  "Wherever the slash twenty-four was accepted, it won the longest match.",
  "D N S never changed. Miners got a T C P reset, reconnected to the same I P, and reached the attacker.",
  "It accepted any username and password, and credited the work to the attacker's own account.",
  "Stratum V one runs as plain T C P, so the miner can't verify the server.",
  "So what does R P K I actually check?",
 ]),
 dict(id="rov1", visual="checklist", params={"items": ["VALID: ROA matches", "INVALID: no match", "NOT FOUND: no ROA"]},
      badge="ORIGIN VALIDATION", bullets=[], q=[[5, 1150, 420]], close=[0],
      kw=["three things", "RFC 6811", "Valid", "Invalid", "Not found", "!this one"], lines=[
  "Three things: a prefix, a maximum length, and the origin A S, signed in a R O A.",
  "R F C sixty-eight eleven gives every route one of three states.",
  "Valid means at least one R O A matches the route.",
  "Invalid means a R O A covers the prefix, but none matches: wrong origin, or too long.",
  "Not found means no R O A covers it at all.",
  "So where did this one land?",
 ]),
 dict(id="maxlen1", visual="bgprpki", params={**G, "flows": [{"path": ANN_DROP, "color": "coral", "at": 1}, {"path": GOOD, "color": "teal", "at": 3}],
      "hl": {"roa": 1, "ta": 2},
      "marks": [M(4.6, 3.2, "MAX LENGTH 20", "gold", 1), M(1.55, 1.95, "/24 > 20: INVALID", "coral", 2), M(-4.6, 1.45, "ORIGIN OK", "gold", 2)]},
      badge="TOO LONG = INVALID", bullets=[], q=[[5, 400, 540]], close=[0],
      kw=["Invalid", "maxLength of 20", "too long", "real origin", "dropped", "!allowed"], lines=[
  "Invalid.",
  "Per Ipregistry's analysis of public B G P data, the R O A covered the slash twenty with a max length of twenty.",
  "A slash twenty-four is too long for that R O A.",
  "The forged path carried the real origin, but the length still failed.",
  "Any network that drops invalids dropped it.",
  "But what if the R O A had allowed slash twenty-fours?",
 ]),
 dict(id="loose1", visual="bgprpki", params={**G, "flows": [{"path": ["hij", "ta", "mine"], "color": "coral", "at": 1}, {"path": HIJ, "color": "coral", "at": 2}],
      "hl": {"roa": 1, "fake": 2},
      "marks": [M(4.6, 3.2, "IF MAX LENGTH 24?", "coral", 1), M(1.55, 1.95, "FORGED /24: VALID", "coral", 2),
                M(0.0, -1.95, "MINIMAL ROAS", "teal", 4)]},
      badge="THE LOOSE ROA TRAP", warn=True, bullets=[], q=[[5, 400, 540]], close=[0],
      kw=["valid", "only route", "RFC 9319", "minimal ROAs", "!still spread"], lines=[
  "Then the forged route would have been valid.",
  "Origin validation can't see a forged path. And since the owner didn't announce that slash twenty-four, the hijack is the only route for it.",
  "That's the forged origin sub-prefix hijack in R F C ninety-three nineteen.",
  "Its advice: operators should use minimal R O As, and avoid max length unless every allowed prefix is really announced.",
  "Here, the R O A was tight. So why did the route still spread?",
 ]),
 dict(id="drop1", visual="bgprpki", params={**G, "flows": [{"path": ANN_DROP, "color": "coral", "at": 1}, {"path": ANN_BAD, "color": "coral", "at": 2},
      {"path": HIJ, "color": "coral", "at": 3}], "hl": {"ta": 1, "tb": 2},
      "marks": [M(1.55, 1.95, "DROPPED IN ~90 S", "teal", 1), M(-1.55, 1.95, "PASSED IT ON", "coral", 2),
                M(0.0, -1.95, "49 OF 51 RIS PEERS", "coral", 3)]},
      badge="ONLY WHERE IT'S ENFORCED", warn=True, bullets=[], q=[[4, 400, 540]], close=[0],
      kw=["drops invalids", "90 seconds", "!passed it on", "49 of 51", "on a Cisco router"], lines=[
  "Because validation only helps on routers that drop invalids.",
  "Ipregistry saw one transit network drop the slash twenty-four within about ninety seconds.",
  "Other large transit networks passed it on.",
  "The route still reached forty-nine of fifty-one R I S peers behind one of them.",
  "So what does dropping invalids look like on a Cisco router?",
 ]),
 dict(id="cli1", visual="cli", params={"title": "IOS XR · ORIGIN VALIDATION", "note": "Cisco white paper 217020; NLNOG BGP Filter Guide", "lines": [
      ["router bgp 100", 1], [" rpki server 192.168.122.120", 1], ["  transport tcp port 3323", 1], ["  refresh-time 900", 1],
      [" address-family ipv4 unicast", 2], ["*  bgp origin-as validation enable", 2],
      ["route-policy rpki-validate", 3], ["*  if validation-state is invalid then", 3], ["*    drop", 3], ["  endif", 3], ["end-policy", 3]]},
      badge="IOS XR", bullets=[], q=[[4, 1195, 130]], close=[0],
      kw=["three parts", "validator", "origin-as validation", "drop", "!IOS XE"], lines=[
  "On I O S X R, three parts.",
  "Point B G P at an R P K I validator, as in Cisco's white paper.",
  "Enable origin A S validation under the address family.",
  "Then the N L N O G B G P filter guide adds a route policy: if the validation state is invalid, drop.",
  "And on I O S X E?",
 ]),
 dict(id="cli2", visual="cli", params={"title": "IOS XE · DROP INVALIDS", "note": "NLNOG BGP Filter Guide: Rejecting RPKI Invalid BGP Routes", "lines": [
      ["router bgp 64500", 1], [" bgp rpki server tcp 10.1.1.6", 1], [" address-family ipv4", 2], ["*  bgp bestpath prefix-validate disable", 2],
      ["!", 2], ["route-map ebgp-in deny 1", 3], ["* match rpki invalid", 3], ["!", 3]]},
      badge="IOS XE", bullets=[], q=[[5, 1195, 130]], close=[0],
      kw=["route map", "RPKI server", "best path", "deny", "RFC 10102", "!own prefixes"], lines=[
  "Same idea, with a route map.",
  "Configure the R P K I server under the B G P process.",
  "The guide turns off validity in best path selection with B G P best path prefix validate disable.",
  "Then the inbound route map denies anything that matches R P K I invalid.",
  "R F C ten one oh two, from November, adds: don't carry validation states in communities over E B G P.",
  "So that's the receiving side. What about your own prefixes?",
 ]),
 dict(id="own1", visual="bgprpki", params={**G, "flows": [{"path": GOOD, "color": "teal", "at": 1}, {"path": ANN_DROP, "color": "coral", "at": 1}],
      "hl": {"pool": 1, "roa": 2},
      "marks": [M(4.6, -0.45, "ANNOUNCE THE /24", "teal", 1), M(4.6, 3.2, "ROA = EXACT LENGTH", "teal", 2),
                M(-1.55, 1.95, "WATCH MORE-SPECIFICS", "gold", 3), M(-4.6, -0.45, "STRATUM V2 / TLS", "teal", 4)]},
      badge="THE SIGNING SIDE", bullets=[], q=[[5, 400, 540]], close=[0],
      kw=["what you announce", "!only route", "exact length", "more specific", "Stratum V2", "!checklist"], lines=[
  "Sign exactly what you announce.",
  "Braiins and Ipregistry suggest announcing the pool's slash twenty-four yourself, so a forged one is never the only route.",
  "Then publish a R O A for exactly that length.",
  "Watch for new more specific announcements. Origin change alerts miss a forged origin.",
  "And Braiins tells miners to replace plain Stratum V one with Stratum V2, or T L S with certificate checks.",
  "So what's the checklist?",
 ]),
 dict(id="recap1", visual="checklist", params={"items": ["Minimal ROAs", "Drop invalids", "Announce + watch", "Encrypt the app"]},
      badge="SIGN TIGHT, DROP INVALID", bullets=[], close=[0], kw=["Four", "minimal", "Drop", "Announce", "Encrypt"], lines=[
  "Four checks.",
  "Publish minimal R O As.",
  "Drop invalids on every E B G P session.",
  "Announce the more specifics you care about, and watch for new ones.",
  "Encrypt the application.",
 ]),
 dict(id="end1", visual="bgprpki", params={**G, "flows": [{"path": ANN_DROP, "color": "coral", "at": 0}, {"path": GOOD, "color": "teal", "at": 0}],
      "hl": {"ta": 0},
      "marks": [M(1.55, 1.95, "DROP INVALID", "teal", 0), M(4.6, 3.2, "SIGN TIGHT", "teal", 0)]},
      badge="THE TAKEAWAY", bullets=[], close=[1], kw=["invalid", "tight", "comments"], lines=[
  "So R P K I did mark the route invalid.",
  "It only protects you where the R O A is tight and the next network drops invalids.",
  "Do your upstreams drop R P K I invalids? Tell me in the comments.",
 ]),
]

BLOG = {"title": "SIGN TIGHT, DROP INVALID", "subtitle": "BGP RPKI route origin validation",
        "before": "NO ROV: the forged /24 wins", "after": "ROV: the invalid /24 is dropped",
        "before_scene": "lpm1", "after_scene": "maxlen1",
        "credit": "Based on: RFC 6811 and RFC 9319 (IETF); route data per Ipregistry"}

CREDIT = CREDIT_TXT
CREDIT_SCENES = ["hook1", "lpm1", "maxlen1", "loose1", "drop1", "own1", "end1"]

HOOK = {"tag": "BGP HIJACK · RPKI", "line1": "RPKI SAID INVALID.", "line2": "1,000+ SITES HIJACKED", "dur": 5}

if __name__ == "__main__":
    print("words", sum(len(l.split()) for s in SCENES for l in s["lines"]), "scenes", len(SCENES))
