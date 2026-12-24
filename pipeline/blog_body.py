#!/usr/bin/env python3
"""Turn a blog article written in light Markdown into the HTML used in blog/posts/*.json.

Supports paragraphs, ## and ### headings, - and 1. lists, | tables |, ``` code blocks, **bold**, `code` and [text](https://...).
Check a draft: python3 pipeline/blog_body.py article.md  (prints the word count and any problems)
"""
import html, re, sys

CELL = "text-align:left;padding:8px;border-bottom:1px solid #ddd;vertical-align:top"
HEAD = "text-align:left;padding:8px;border-bottom:2px solid #333"
PRE = "background:#f4f4f4;padding:12px;overflow-x:auto;white-space:pre;font-size:90%"


def inline(s):
    out = []
    for i, part in enumerate(re.split(r"`([^`]+)`", s)):
        t = html.escape(part, quote=False)
        if i % 2:
            out.append(f"<code>{t}</code>"); continue
        t = re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
        out.append(re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t))
    return "".join(out)


def to_html(text):
    lines, out, i = text.strip().splitlines(), [], 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1; continue
        if s.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            out.append(f'<pre style="{PRE}"><code>' + html.escape("\n".join(lines[i + 1:j]), quote=False) + "</code></pre>")
            i = j + 1; continue
        m = re.match(r"(#{2,3}) (.+)", s)
        if m:
            n = len(m[1]); out.append(f"<h{n}>{inline(m[2])}</h{n}>"); i += 1; continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            tr = lambda r, tag, css: "<tr>" + "".join(f'<{tag} style="{css}">{inline(c)}</{tag}>' for c in r) + "</tr>"
            out.append('<div style="overflow-x:auto"><table style="border-collapse:collapse;width:100%;margin:1em 0">\n'
                       + "\n".join([tr(rows[0], "th", HEAD)] + [tr(r, "td", CELL) for r in rows[1:]]) + "\n</table></div>")
            continue
        for tag, pat in (("ul", r"- (.+)"), ("ol", r"\d+\. (.+)")):
            if re.match(pat, s):
                items = []
                while i < len(lines) and re.match(pat, lines[i].strip()):
                    items.append(f"  <li>{inline(re.match(pat, lines[i].strip())[1])}</li>"); i += 1
                out.append(f"<{tag}>\n" + "\n".join(items) + f"\n</{tag}>")
                break
        else:
            out.append(f"<p>{inline(s)}</p>"); i += 1
    return "\n".join(out)


def problems(text):
    """Why a draft is not yet a blog article. Empty list = fine."""
    bad, words = [], len(text.split())
    blocks = [b.strip() for b in text.strip().split("\n\n")]
    prose = sum(len(b.split()) for b in blocks if not re.match(r"[#|`-]|\d+\. ", b))
    if words < 600:
        bad.append(f"only {words} words: a blog article needs 600-900")
    if text.count("\n## ") < 4:
        bad.append("fewer than 4 '## ' headings")
    if prose < words * 0.45:
        bad.append("mostly lists and tables: explain more in full sentences")
    if re.match(r"[#|`-]", blocks[0]) or re.match(r"[#|`-]", blocks[1]):
        bad.append("open with two paragraphs that set up the problem")
    if re.search(r"(?m)^Sources:|(^|\s)#[A-Z]\w+", text):
        bad.append("leave out the Sources line and hashtags: they come from the LinkedIn text")
    return bad


if __name__ == "__main__":
    t = open(sys.argv[1], encoding="utf-8").read()
    print(len(t.split()), "words;", "; ".join(problems(t)) or "ok")
