# -*- coding: utf-8 -*-
"""Build the static site from data/content.json.

Usage:
  python3 tools/build.py          # rebuild index.html and sources.html
  python3 tools/build.py --now    # also set "Last updated" to the current NZ time first
Edit data/content.json (the only file with content), then rebuild and commit.
"""
import json, os, sys, html, datetime, zoneinfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "content.json")
TZ = zoneinfo.ZoneInfo("Pacific/Auckland")
e = html.escape

C = json.load(open(DATA, encoding="utf-8"))
if "--now" in sys.argv:
    n = datetime.datetime.now(TZ)
    h = n.hour % 12 or 12
    ap = "am" if n.hour < 12 else "pm"
    C["meta"]["updated"] = "%s %d %s %d, %d:%02d%s (%s)" % (n.strftime("%A"), n.day, n.strftime("%B"), n.year, h, n.minute, ap, n.strftime("%Z"))
    C["meta"]["updated_iso"] = n.isoformat(timespec="minutes")
    json.dump(C, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

M = C["meta"]
S = C["sources"]
UPDATED = M["updated"]

def srcs(keys):
    out = []
    for k in keys:
        s = S[k]
        out.append('<a href="%s" rel="noopener" target="_blank">%s</a>' % (e(s["href"]), e(s["short"] + (" (unverified)" if s.get("unv") else ""))))
    return '<span class="src">[%s]</span>' % " · ".join(out) if out else ""

def head(title, desc, active):
    nav = [("index.html", "Home"), ("index.html#latest", "Latest"), ("index.html#timeline", "Timeline"), ("index.html#claims", "Claims"),
           ("index.html#nz", "NZ supply"), ("index.html#ransomware", "Ransomware?"), ("index.html#scenarios", "Scenarios"),
           ("index.html#shoppers", "For shoppers"), ("sources.html", "Sources")]
    lis = "".join('<li><a href="%s">%s</a></li>' % (h, t) for h, t in nav)
    return ('<!doctype html>\n<html lang="en-NZ"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n<link rel="stylesheet" href="assets/style.css"></head>\n'
            '<body class="night"><a class="skip" href="#main">Skip to content</a>\n'
            '<header class="site"><div class="wrap"><a class="brand" href="index.html">Woolworths cyberattack <span>What is known</span></a>\n'
            '<nav aria-label="Main"><ul>%s</ul></nav></div></header>\n<main id="main" class="wrap">' % (e(title), e(desc), lis))

def foot():
    return ('</main>\n<footer class="site"><div class="wrap"><p><strong>Last updated %s.</strong> An independent summary of public reporting. '
            'Not affiliated with Woolworths, Foodstuffs or any news outlet. Items labelled unverified come from social media, anonymous sources or '
            'unconfirmed claims and are leads, not facts. Always check the original sources. <a href="sources.html">Sources</a> · '
            '<a href="data/content.json">Data (JSON)</a> · <a href="https://github.com/hexcodex-cyber/woolworths-hack">Source on GitHub</a></p></div></footer>\n</body></html>' % e(UPDATED))

def badge(cls, text):
    return '<span class="badge b-%s">%s</span>' % (cls, e(text))

def table(cols, rows):
    h = "".join("<th scope=\"col\">%s</th>" % e(c) for c in cols)
    return '<div class="tablewrap"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (h, "".join(rows))

p = []
p.append(head(M["title"] + " · Last updated " + UPDATED, M["summary"][:300], "home"))
p.append('<section class="dash-hero">\n<p class="kicker">%s</p>\n<h1>%s</h1>\n<p class="dash-sub"><strong>Last updated %s</strong></p>\n<p class="dash-note">%s</p>\n</section>' % (e(M["kicker"]), e(M["h1"]), e(UPDATED), e(M["summary"])))
# tiles
t = []
for x in C["tiles"]:
    t.append('<li class="tile t-%s"><span class="lbl">%s</span><b>%s</b><span class="sub">%s</span> %s</li>' % (x["cls"], e(x["label"]), e(x["state"]), e(x["note"]), srcs(x["src"])))
p.append('<section aria-labelledby="status"><h2 id="status">Where things stand</h2><ul class="tiles">%s</ul></section>' % "".join(t))
# latest
l = []
for x in C["latest"]:
    l.append('<li><time datetime="%s">%s</time><p>%s %s</p><p class="meta">%s %s</p></li>' % (e(x["when"]), e(x["stamp"]), badge(x["cls"], x["tag"]), e(x["text"]), "", srcs(x["src"])))
p.append('<section aria-labelledby="latest"><h2 id="latest">Latest developments</h2><p class="dash-note">The newest sourced items found at the last check. Times are NZ time (NZDT, UTC+13) unless marked Australia.</p><ul class="dash-dev">%s</ul></section>' % "".join(l))
# timeline
l = []
for x in C["timeline"]:
    l.append('<li><time datetime="%s">%s</time><p><strong>%s.</strong> %s %s</p></li>' % (e(x["iso"]), e(x["lead"]), e(x["title"]), e(x["text"]), srcs(x["src"])))
p.append('<section aria-labelledby="timeline"><h2 id="timeline">Timeline</h2><p class="dash-note">All times NZDT unless marked.</p><ul class="dash-dev">%s</ul></section>' % "".join(l))
# claims
rows = []
for c, st, cls, sk in C["claims"]:
    rows.append("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (e(c), badge(cls, st), srcs(sk) or '<span class="muted">No source found</span>'))
p.append('<section aria-labelledby="claims"><h2 id="claims">Confirmed vs unconfirmed</h2><p class="dash-note">Unverified means it comes from social media, a contact or unnamed sources.</p>%s</section>' % table(["Claim", "Status", "Source"], rows))
# nz
n = C["nz"]
rows = ["<tr><td>%s</td><td>%s</td></tr>" % (e(a), e(b)) for a, b in n["rows"]]
paras = "".join("<p>%s %s</p>" % (e(x["text"]), srcs(x["src"])) for x in n["paras"])
soc = "".join("<li>%s %s</li>" % (e(x["text"]), srcs(x["src"])) for x in n["social"])
p.append('<section aria-labelledby="nz"><h2 id="nz">NZ supply chain and stores</h2>%s<p class="small muted">Sources: %s</p>%s<h3>What people on Reddit and X are saying (all unverified)</h3><ul class="facts">%s</ul></section>' % (table(["Area", "Status"], rows), srcs(n["src"]), paras, soc))
# ransomware
r = C["ransom"]
rows = ["<tr><td>%s</td><td>%s</td></tr>" % (e(a), e(b)) for a, b in r["rows"]]
p.append('<section aria-labelledby="ransomware"><h2 id="ransomware">Is it ransomware?</h2><p class="dash-note">Woolworths has not said. The table separates what is known from what is inferred.</p>%s<p class="small muted">Sources: %s</p></section>' % (table(["Point", "Known or inferred"], rows), srcs(r["src"])))
# scenarios
l = ['<li><time>Scenario %s</time><p><strong>%s.</strong> %s</p></li>' % (e(x["lead"]), e(x["title"]), e(x["text"])) for x in C["scenarios"]]
p.append('<section aria-labelledby="scenarios"><h2 id="scenarios">Possible scenarios, next 1–2 weeks</h2><p class="dash-note">These are scenarios to watch, not predictions. No probabilities are given because none are known.</p><ul class="dash-dev">%s</ul></section>' % "".join(l))
# shoppers
s = C["shoppers"]
p.append('<section aria-labelledby="shoppers"><h2 id="shoppers">What this means for shoppers</h2><ul class="facts">%s</ul><p class="small muted">Sources: %s</p></section>' % ("".join("<li>%s</li>" % e(i) for i in s["items"]), srcs(s["src"])))
p.append(foot())
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write("\n".join(p))

# sources page
q = [head("Sources · " + M["title"], "Sources for the Woolworths cyberattack briefing.", "sources")]
q.append('<section class="dash-hero"><p class="kicker">Sources &amp; method</p><h1>Sources</h1><p class="dash-sub"><strong>Last updated %s</strong></p>'
         '<p class="dash-note">Every claim on the site links to one or more of these. Items from Reddit and X are unverified and are used only as leads. '
         'Some outlets show times in Australian Eastern time; those are converted to NZ time where the time is given. Method: public web pages and public posts only; '
         'nothing is quoted from private sources. Corrections are welcome via the GitHub repository.</p></section>' % e(UPDATED))
l = []
for k in C["sources_order"]:
    x = S[k]
    l.append('<li><a href="%s" rel="noopener" target="_blank">%s</a><p class="meta">%s · %s%s</p></li>' % (e(x["href"]), e(x["t"]), e(x["site"]), e(x["when"]), " · <strong>unverified</strong>" if x.get("unv") else ""))
q.append('<section><h2>All sources (%d)</h2><ul class="dash-dev">%s</ul></section>' % (len(l), "".join(l)))
q.append(foot())
open(os.path.join(ROOT, "sources.html"), "w", encoding="utf-8").write("\n".join(q))
print("built; last updated:", UPDATED)
