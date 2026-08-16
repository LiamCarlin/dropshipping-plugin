#!/usr/bin/env python3
"""
Pre-zip gate for a hand-authored Shopify theme.

    python3 validate_theme.py /path/to/theme        (defaults to cwd)

Ten checks, ordered by how badly the failure hurts. Every one of them exists
because it shipped broken at least once. Exit code 1 on any blocking failure,
so it drops straight into a build script.

The expensive lesson is check 5b: a range value that is off its schema `step`
makes Shopify treat the ENTIRE JSON template as invalid. The route then 404s
with no error in the theme editor, no error in the logs, and no clue anywhere.
"""
import json, os, re, sys, glob

T = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd())
fail, warn = [], []
def rel(p): return os.path.relpath(p, T)

if not os.path.isdir(os.path.join(T, "sections")):
    sys.exit(f"{T} does not look like a theme (no sections/ directory)")

# ---------- 1. the two mandatory layout objects -------------------------------
# Missing content_for_header silently kills analytics, apps and the pixel.
layout_path = os.path.join(T, "layout", "theme.liquid")
layout = open(layout_path).read() if os.path.exists(layout_path) else ""
if not layout:
    fail.append("layout/theme.liquid is missing entirely")
for obj in ("content_for_header", "content_for_layout"):
    if "{{ %s }}" % obj not in layout and "{{%s}}" % obj not in layout:
        fail.append(f"layout/theme.liquid is missing {{{{ {obj} }}}}")

# ---------- 2. every JSON parses ----------------------------------------------
json_files = (glob.glob(f"{T}/config/*.json")
              + glob.glob(f"{T}/templates/**/*.json", recursive=True)
              + glob.glob(f"{T}/locales/*.json")
              + glob.glob(f"{T}/sections/*.json"))
parsed = {}
for f in json_files:
    try:
        parsed[f] = json.load(open(f))
    except Exception as e:
        fail.append(f"{rel(f)} is not valid JSON: {e}")

# ---------- collect section schemas -------------------------------------------
schemas, sec_src = {}, {}
for f in glob.glob(f"{T}/sections/*.liquid"):
    name = os.path.basename(f)[:-7]
    src = open(f).read()
    sec_src[name] = src
    m = re.search(r"{%\s*schema\s*%}(.*?){%\s*endschema\s*%}", src, re.S)
    if not m:
        fail.append(f"sections/{name}.liquid has no {{% schema %}} block")
        continue
    try:
        schemas[name] = json.loads(m.group(1))
    except Exception as e:
        fail.append(f"sections/{name}.liquid schema is not valid JSON: {e}")

# ---------- 3. schema / usage agreement ---------------------------------------
for name, src in sec_src.items():
    sch = schemas.get(name)
    if not sch:
        continue
    body = re.sub(r"{%\s*schema\s*%}.*?{%\s*endschema\s*%}", "", src, flags=re.S)
    sec_ids = {s["id"] for s in sch.get("settings", []) if "id" in s}
    blk_ids = set()
    for b in sch.get("blocks", []):
        for s in b.get("settings", []) or []:
            if "id" in s:
                blk_ids.add(s["id"])
    for used in set(re.findall(r"section\.settings\.([a-zA-Z0-9_]+)", body)):
        if used not in sec_ids:
            fail.append(f"sections/{name}.liquid uses section.settings.{used} — not in its schema")
    for used in set(re.findall(r"block\.settings\.([a-zA-Z0-9_]+)", body)):
        if used not in blk_ids:
            fail.append(f"sections/{name}.liquid uses block.settings.{used} — not in its schema")

# ---------- 4. render / section targets exist ---------------------------------
snippets = {os.path.basename(p)[:-7] for p in glob.glob(f"{T}/snippets/*.liquid")}
all_liquid = glob.glob(f"{T}/**/*.liquid", recursive=True)
for f in all_liquid:
    src = open(f).read()
    for tgt in re.findall(r"{%-?\s*render\s+'([^']+)'", src):
        if tgt not in snippets:
            fail.append(f"{rel(f)} renders snippet '{tgt}' which does not exist")
    for tgt in re.findall(r"{%-?\s*section\s+'([^']+)'", src):
        if tgt not in sec_src:
            fail.append(f"{rel(f)} includes section '{tgt}' which does not exist")
    for tgt in re.findall(r"{%-?\s*sections\s+'([^']+)'", src):
        if not os.path.exists(f"{T}/sections/{tgt}.json"):
            fail.append(f"{rel(f)} includes section group '{tgt}' which does not exist")

# ---------- 5. templates: types valid, blocks populated -----------------------
def check_container(path, data):
    for sid, sec in (data.get("sections") or {}).items():
        stype = sec.get("type")
        if stype not in schemas:
            fail.append(f"{rel(path)} → section '{sid}' has type '{stype}' with no matching section file")
            continue
        sch = schemas[stype]
        declared = {b["type"] for b in sch.get("blocks", [])}
        # JSON templates IGNORE presets. A section that declares blocks and has
        # none written in renders as an empty shell — valid, invisible, wrong.
        if declared and "@app" not in declared and not sec.get("blocks"):
            fail.append(f"{rel(path)} → '{sid}' ({stype}) declares blocks but none are populated — renders empty")
        for bid, blk in (sec.get("blocks") or {}).items():
            if blk.get("type") not in declared:
                fail.append(f"{rel(path)} → '{sid}' block '{bid}' type '{blk.get('type')}' not declared in {stype}")
            allowed = set()
            for b in sch.get("blocks", []):
                if b["type"] == blk.get("type"):
                    allowed = {s["id"] for s in (b.get("settings") or []) if "id" in s}
            for k in (blk.get("settings") or {}):
                if k not in allowed:
                    fail.append(f"{rel(path)} → '{sid}'/'{bid}' sets unknown block setting '{k}'")
        allowed_sec = {s["id"] for s in sch.get("settings", []) if "id" in s}
        for k in (sec.get("settings") or {}):
            if k not in allowed_sec:
                fail.append(f"{rel(path)} → '{sid}' sets unknown section setting '{k}'")
        for bid in (sec.get("block_order") or []):
            if bid not in (sec.get("blocks") or {}):
                fail.append(f"{rel(path)} → '{sid}' block_order references missing block '{bid}'")
    for sid in (data.get("order") or []):
        if sid not in (data.get("sections") or {}):
            fail.append(f"{rel(path)} order references missing section '{sid}'")

for f, data in parsed.items():
    if ("/templates/" in f or "/sections/" in f) and isinstance(data, dict) and "sections" in data:
        check_container(f, data)

# ---------- 5b. range VALUES must align to their schema step ------------------
# THE SILENT 404. focal_y: 38 against step: 5 invalidated an entire index.json
# and the homepage returned 404 with no error anywhere in the admin.
range_defs = {}
for name, sch in schemas.items():
    d = {}
    for s in sch.get("settings", []):
        if s.get("type") == "range":
            d[s["id"]] = (s["min"], s["max"], s["step"])
    for b in sch.get("blocks", []):
        for s in (b.get("settings") or []):
            if s.get("type") == "range":
                d[s["id"]] = (s["min"], s["max"], s["step"])
    range_defs[name] = d

for f, data in parsed.items():
    if not (isinstance(data, dict) and "sections" in data):
        continue
    for sid, sec in (data.get("sections") or {}).items():
        rd = range_defs.get(sec.get("type"), {})
        for k, v in (sec.get("settings") or {}).items():
            if k in rd and isinstance(v, (int, float)):
                lo, hi, st = rd[k]
                n = (v - lo) / st
                if v < lo or v > hi or abs(n - round(n)) > 1e-9:
                    fail.append(f"{rel(f)} → '{sid}' range '{k}' = {v} is off its step "
                                f"(min {lo}, max {hi}, step {st}) — Shopify will invalidate this template")

# ---------- 6. add-to-cart posts a real variant id ----------------------------
# /cart/add.js has no concept of options[...]. A form without a variant id
# either fails or silently adds the wrong variant.
for f in all_liquid:
    src = open(f).read()
    if "/cart/add" in src or 'action="{{ routes.cart_add_url }}"' in src:
        if 'name="id"' not in src:
            warn.append(f"{rel(f)} posts to cart/add without a name=\"id\" field — check the variant is real")

# ---------- 7. srcset without a sizes attribute -------------------------------
for f in all_liquid:
    for n, line in enumerate(open(f), 1):
        if "widths:" in line and "sizes:" not in line and "image_tag" in line:
            warn.append(f"{rel(f)}:{n} declares widths without sizes — browsers will pick a tiny candidate")

# ---------- 8. every CSS custom property referenced is defined ----------------
css = "".join(open(p).read() for p in glob.glob(f"{T}/assets/*.css"))
defined = set(re.findall(r"^\s*(--[a-z0-9-]+)\s*:", layout, re.M))
defined |= set(re.findall(r"(--[a-z0-9-]+)\s*:", css))
for v in set(re.findall(r"var\((--[a-z0-9-]+)", css)):
    if v not in defined:
        fail.append(f"assets CSS references {v} which is never defined")

# ---------- 9. placeholder scan ----------------------------------------------
PLACEHOLDER = re.compile(r"\[INSERT|\[TODO|\[CONFIRM|LOREM IPSUM|XXXX", re.I)
for f in all_liquid + json_files:
    for n, line in enumerate(open(f), 1):
        if PLACEHOLDER.search(line):
            fail.append(f"{rel(f)}:{n} contains a placeholder: {line.strip()[:80]}")

# ---------- 10. claim scan ----------------------------------------------------
# TIER A is never acceptable: permanence, health, regulatory.
# TIER B depends on the claim tier agreed with the operator — see
# references/claim-calibration.md. Both only warn; a human reads the context.
TIER_A = ["weight loss", "fat loss", "burns fat", "clinically proven", "cellulite",
          "doctor recommended", "fda approved", "fda cleared", "hypoallergenic",
          "cures", "treats", "waist train", "permanent results"]
TIER_B = ["tummy control", "butt lift", "slimming", "slimmer", "snatched",
          "body shaping", "sculpt", "contouring", "flatten"]
copy_files = all_liquid + [f for f in json_files if "/templates/" in f or "/sections/" in f]
for f in copy_files:
    low = open(f).read().lower()
    for term in TIER_A:
        if term in low:
            fail.append(f"{rel(f)} contains '{term}' — health/permanence claim, not shippable at any tier")
    for term in TIER_B:
        if term in low:
            warn.append(f"{rel(f)} contains '{term}' — tier 3 vocabulary, confirm the operator chose it")

# ---------- report ------------------------------------------------------------
print("=" * 70)
if fail:
    print(f"FAIL — {len(fail)} blocking issue(s)\n")
    for x in fail: print("  x", x)
else:
    print("PASS — all blocking checks clear")
if warn:
    print(f"\n{len(warn)} thing(s) to read by eye:\n")
    for x in warn: print("  -", x)
print("=" * 70)
sys.exit(1 if fail else 0)
