#!/usr/bin/env python3
"""2026-12-15 breeder ruling: every inquiry form drops the resale question, the surrendered-pet
question (+ its details box) and the Local Pickup delivery option. Nothing else in the forms moves."""
import re, subprocess, sys
files = subprocess.run(["grep", "-rlE", "resale_screening|Pickup in Midland, TX|dlv-midland|Local Pickup · Free",
                        "src/pages", "src/components"], capture_output=True, text=True).stdout.split()
def drop(t, name):
    """Remove each whole <fieldset> that holds radios called `name` (plus an inq-field wrapper)."""
    n = 0
    while True:
        i = t.find(f'name="{name}"')
        if i < 0: return t, n
        s, e = t.rfind("<fieldset", 0, i), t.find("</fieldset>", i) + len("</fieldset>")
        assert 0 <= s < i < e and t.count("<fieldset", s, e) == 1, name
        w = re.search(r'<div class="inq-field">\s*$', t[:s])
        if w:
            c = re.match(r"\s*</div>", t[e:]); assert c
            s, e = w.start(), e + c.end()
        t = t[:s].rstrip(" \t") + t[e:].lstrip(" \t").removeprefix("\n"); n += 1
bad = []
for f in files:
    t0 = t = open(f).read()
    t, a = drop(t, "resale_screening"); t, b = drop(t, "surrender_history")
    t, c = re.subn(r'[ \t]*<(div|label)\b[^>]*data-surrender-details[^>]*>.*?name="surrender_details".*?</textarea>\s*</\1>\n?', "", t, flags=re.S)
    if not c:  # router/hub variant: the details label carries no data attribute
        t, c = re.subn(r'[ \t]*<label\b(?:(?!</label>).)*?name="surrender_details"(?:(?!</label>).)*?</label>\n?', "", t, flags=re.S)
    t = re.sub(r"[ \t]*<!-- Field \d: (?:Surrender history|Resale screening).*?-->\n", "", t, flags=re.S)
    d = 0
    for m in list(re.finditer(r'[ \t]*<label\b(?:(?!</label>).)*?type="radio"(?:(?!</label>).)*?</label>\n?', t, re.S))[::-1]:
        if re.search(r"Local Pickup|Pickup in Midland|dlv-midland", m.group(0)):
            t = t[:m.start()] + t[m.end():]; d += 1
    print(f"{f:75} resale {a} surrender {b} details {c} pickup {d}")
    if re.search(r"resale_screening|surrender_(history|details)|data-surrender", t) or not (a == b == c): bad.append(f)
    if t != t0 and "--dry" not in sys.argv: open(f, "w").write(t)
print("UNRESOLVED", bad); sys.exit(bool(bad))
