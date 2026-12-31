"""Add the two speaker icons (sound, sound-off) to the set. Usage: python3 scripts/add-sound-icons.py [repo root]
Safe to run again: it replaces its own two entries. Check the result with scripts/validate-icons.py."""
import json, re, sys
from pathlib import Path

HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72" fill="none" '
        'stroke-linecap="round" stroke-linejoin="round">')
INK, ORANGE, CREAM = "#1C1917", "#E85D04", "#FFF6EE"
SPEAKER = [
    ("M10 28h12l16-13v42L22 44H10a3 3 0 0 1-3-3V31a3 3 0 0 1 3-3z", ORANGE, INK, 2.8),
    ("M22 28v16", None, INK, 2.4),
    ("M46 28a11 11 0 0 1 0 16", None, INK, 3.6),
    ("M53 20a22 22 0 0 1 0 32", None, INK, 3.6),
]
SLASH = "M12 8l50 56"
ICONS = {
    "sound": ("interface", ["sound", "speaker", "volume", "audio", "listen"], SPEAKER),
    # The cream line under the slash keeps it readable in color; the line variant has one ink, so it is left out there.
    "sound-off": ("interface", ["mute", "sound", "speaker", "volume", "silent"],
                  SPEAKER + [(SLASH, None, CREAM, 9), (SLASH, None, INK, 4)]),
}


def svg(paths, line):
    rows = [HEAD]
    for d, fill, stroke, width in paths:
        if line and stroke == CREAM:
            continue
        paint = f'fill="{fill}" ' if fill and not line else ""
        rows.append(f'  <path d="{d}" {paint}stroke="{"currentColor" if line else stroke}" stroke-width="{width}"/>')
    return "\n".join(rows + ["</svg>"])


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    raw = (root / "orangemoji.json").read_text()
    catalog = [c for c in json.loads(raw) if c["name"] not in ICONS]
    for name, (category, tags, paths) in ICONS.items():
        color, line = svg(paths, False), svg(paths, True)
        (root / "icons/color" / f"{name}.svg").write_text(color)
        (root / "icons/line" / f"{name}.svg").write_text(line)
        catalog.append({"name": name, "category": category, "tags": tags, "color": color, "line": line})
    (root / "orangemoji.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""))
    page = (root / "index.html").read_text()
    page, icons = re.subn(r"(?m)^const ICONS = \[.*\];$", lambda m: "const ICONS = " + json.dumps(catalog) + ";", page)
    page, count = re.subn(r'(<b id="count">)\d+(</b>)', rf"\g<1>{len(catalog)}\g<2>", page)
    assert icons == 1 and count == 1, (icons, count)
    (root / "index.html").write_text(page)
    print(len(ICONS), "icons written;", len(catalog), "total")
