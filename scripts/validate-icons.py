"""Check the icon set is internally consistent: files, catalogue, site page, grid, palette and naming.
Usage: python3 scripts/validate-icons.py [repo root]   (exit 1 if anything fails). Standard library only."""
import json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

PALETTE = {"#E85D04", "#1C1917", "#FFF6EE", "#FFD7C2", "#E6B325", "#1E3A5F", "#FFFCFA", "#3D6FA8", "#2F6F4E"}
HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72" fill="none" '
        'stroke-linecap="round" stroke-linejoin="round">')
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
passed, failed, skipped = [], [], []


def check(label, cond, detail=""):
    (passed if cond else failed).append(label + (f" — {detail}" if detail and not cond else ""))


catalog = json.loads((root / "orangemoji.json").read_text())
check("catalogue parses as JSON", True)
names = [c["name"] for c in catalog]
check("names are unique", len(names) == len(set(names)), f"duplicates: {[n for n in names if names.count(n) > 1]}")
check("names are lowercase kebab-case", all(NAME.match(n) for n in names), str([n for n in names if not NAME.match(n)]))

for c in catalog:
    n = c["name"]
    check(f"{n}: has name/category/tags/color/line", set(c) == {"name", "category", "tags", "color", "line"}, str(sorted(c)))
    check(f"{n}: has at least two tags", isinstance(c.get("tags"), list) and len(c["tags"]) >= 2)
    for mode in ("color", "line"):
        svg = c[mode]
        f = root / "icons" / mode / f"{n}.svg"
        check(f"{n}: icons/{mode}/{n}.svg exists", f.exists())
        if not f.exists():
            continue
        check(f"{n}: {mode} file matches catalogue", f.read_text() == svg)
        check(f"{n}: {mode} uses the set's svg header", svg.startswith(HEAD))
        try:
            ET.fromstring(svg)
            check(f"{n}: {mode} is well-formed XML", True)
        except ET.ParseError as e:
            check(f"{n}: {mode} is well-formed XML", False, str(e))
        colors = set(re.findall(r"#[0-9A-Fa-f]{6}", svg))
        if mode == "color":
            check(f"{n}: color uses the set palette", colors <= PALETTE, f"off-palette {sorted(colors - PALETTE)}")
            check(f"{n}: color has no currentColor", "currentColor" not in svg)
        else:
            check(f"{n}: line is currentColor only", not colors, f"hard-coded {sorted(colors)}")
            check(f"{n}: line paints something", "currentColor" in svg)
        body = svg.split(">", 1)[1]
        check(f"{n}: {mode} every element paints", all("fill=" in el or "stroke=" in el for el in body.split("<")[1:-1] if el.strip()))

for mode in ("color", "line"):
    on_disk = {p.stem for p in (root / "icons" / mode).glob("*.svg")}
    check(f"icons/{mode} has no files outside the catalogue", on_disk == set(names), f"extra {sorted(on_disk - set(names))}")

page = (root / "index.html").read_text()
m = re.search(r"(?m)^const ICONS = (\[.*\]);$", page)
check("index.html inlines the catalogue", bool(m))
if m:
    check("index.html catalogue matches orangemoji.json", json.loads(m.group(1)) == catalog)
m = re.search(r'<b id="count">(\d+)</b>', page)
check("index.html states the icon count", bool(m))
if m:
    check("index.html count matches the catalogue", int(m.group(1)) == len(catalog), f'page says {m.group(1)}, catalogue has {len(catalog)}')

pkg = json.loads((root / "package.json").read_text())
check("package.json ships icons and the catalogue", {"icons", "orangemoji.json"} <= set(pkg.get("files", [])))
skipped.append("rendered appearance and on-grid bounds (checked in a headless render; see the PR contact sheet)")
skipped.append("npm publish (owner's decision, out of scope)")

for f in failed:
    print("FAIL", f)
print(f"\n{len(catalog)} icons checked — passed {len(passed)}, failed {len(failed)}, skipped {len(skipped)}")
for s in skipped:
    print("  skipped:", s)
sys.exit(1 if failed else 0)
