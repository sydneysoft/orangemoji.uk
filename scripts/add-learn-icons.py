"""Generate the 19 StoryLingo lesson-word icons (color + line) in the set's existing style: 72x72 grid,
round caps/joins, #1C1917 outlines, fills from the set's own palette; line variant uses currentColor.
Usage: python3 scripts/add-learn-icons.py <repo root>   (idempotent: re-running rewrites the same 19 icons)
Also refreshes the inlined catalogue and the static count in index.html."""
import json, math, re, sys
from pathlib import Path

# palette already used by the set (no new colours)
FILL = {"o": "#E85D04", "l": "#FFF6EE", "d": "#1C1917", "p": "#FFD7C2", "y": "#E6B325", "s": "#3D6FA8", "g": "#2F6F4E"}
D = FILL["d"]


def tf(cmds, cx, cy, deg=0.0, k=1.0):
    """Place a path written in local coordinates: scale by k, rotate by deg, move the origin to (cx, cy)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    n = lambda v: f"{round(v, 1):g}"
    pt = lambda x, y: f"{n(cx + k * (x * c - y * s))} {n(cy + k * (x * s + y * c))}"
    out = []
    for cmd, *a in cmds:
        if cmd == "A":  # radius, sweep flag, end point (small circular arcs only)
            out.append(f"A{n(a[0] * k)} {n(a[0] * k)} 0 0 {a[1]} {pt(a[2], a[3])}")
        elif cmd == "Z":
            out.append("Z")
        else:  # M, L, C: plain point lists
            out.append(cmd + " ".join(pt(a[i], a[i + 1]) for i in range(0, len(a), 2)))
    return 'd="' + "".join(out) + '"'


# Open hand, palm towards the viewer, origin at the middle of the palm. Drawn from scratch for this set.
HAND = [("M", -14, -2), ("L", -14, -18.5), ("A", 3.5, 1, -7, -18.5), ("L", -7, -22.5), ("A", 3.5, 1, 0, -22.5),
        ("L", 0, -20.5), ("A", 3.5, 1, 7, -20.5), ("L", 7, -14.5), ("A", 3.5, 1, 14, -14.5), ("L", 14, 8),
        ("A", 14, 1, -14, 8), ("C", -18, 6, -23, 1, -24.5, -2.5), ("A", 3.5, 1, -18.5, -6), ("L", -14, -1), ("Z",)]
FINGERS = [("M", -7, -18), ("L", -7, -4), ("M", 0, -22), ("L", 0, -4), ("M", 7, -20), ("L", 7, -4)]
CUFF = [("M", -9, 19), ("L", 9, 19), ("L", 9, 29), ("L", -9, 29), ("Z",)]


def hand(cx, cy, deg, k):
    return [("path", tf(CUFF, cx, cy, deg, k), "o", 2.4), ("path", tf(HAND, cx, cy, deg, k), "p", 2.4),
            ("path", tf(FINGERS, cx, cy, deg, k), "n", 2)]


def face(cy, r):  # the set's dot eyes and a small smile
    return [("path", f'd="M{36 - r * .38:g} {cy + 1}h0M{36 + r * .38:g} {cy + 1}h0"', "n", 3),
            ("path", f'd="M32 {cy + 5.5}c2.5 2 5.5 2 8 0"', "n", 2)]


# element: (tag, attrs, fill role, stroke width[, stroke role]); fill role n = stroke only
ICONS = {
 "hello": ("language", ["hello", "hi", "wave", "greeting", "hand"], hand(34, 34.5, 14, 1) + [
   ("path", 'd="M10 20c-3 4-4 8-3 13M17 12c-2 1-4 3-5 5"', "n", 2.4, "o"),
   ("path", 'd="M62 30c3 4 4 8 3 13M58 22c2 1 4 3 5 5"', "n", 2.4, "o")]),
 "goodbye": ("language", ["goodbye", "bye", "farewell", "leave", "door"], [
   ("rect", 'x="36" y="8" width="28" height="54" rx="3"', "l", 2.4),
   ("path", 'd="M36 8l16 7v49l-16-5z"', "o", 2.4),
   ("circle", 'cx="47" cy="40" r="2.2"', "d", 0),
   ("path", 'd="M30 62h34"', "n", 2.4)] + hand(21, 36, -12, .62)),
 "please": ("language", ["please", "polite", "ask", "request", "open hand"], [
   ("rect", 'x="6" y="38" width="13" height="24" rx="3"', "o", 2.4),
   ("path", 'd="M19 42h9l6.5-7.5a3.6 3.6 0 0 1 5.6 4.5L38 42h20a4.5 4.5 0 0 1 0 9H48l-9 8H19z"', "p", 2.4),
   ("path", 'd="M46 6c1.5 6 4 8.500 10 10-6 1.500-8.500 4-10 10-1.500-6-4-8.500-10-10 6-1.500 8.500-4 10-10z"'.replace("500", "5"), "y", 2),
   ("path", 'd="M24 20v8M20 24h8"', "n", 2.4, "o")]),
 "man": ("faces", ["man", "adult", "person", "he", "people"], [
   ("path", 'd="M12 63c2-13 12-19 24-19s22 6 24 19z"', "o", 2.4),
   ("path", 'd="M30 45l6 7 6-7"', "l", 2),
   ("circle", 'cx="36" cy="26" r="13"', "p", 2.4),
   ("path", 'd="M23 25a13 13 0 0 1 26 0c-4-1-7-3-8-6-4 3-10 5-18 6z"', "o", 2.2)] + face(27, 13)),
 "woman": ("faces", ["woman", "adult", "person", "she", "people"], [
   ("path", 'd="M19 49C19 27 24 14 36 14s17 13 17 35z"', "o", 2.4),
   ("path", 'd="M24 44c-1-8-1-15 1-21M48 44c1-8 1-15-1-21"', "n", 1.8),
   ("path", 'd="M12 63c2-13 12-19 24-19s22 6 24 19z"', "o", 2.4),
   ("path", 'd="M29 45a7 7 0 0 0 14 0"', "p", 2),
   ("circle", 'cx="36" cy="28" r="12"', "p", 2.4),
   ("path", 'd="M24.2 26a12 12 0 0 1 23.6 0c-6.5-.5-10.5-2.5-12-6-1.5 3.5-5.5 5.5-11.6 6z"', "o", 2.2)] + face(29, 12)),
 "boy": ("faces", ["boy", "child", "kid", "son", "people"], [
   ("path", 'd="M17 63c2-10 9-15 19-15s17 5 19 15z"', "o", 2.4),
   ("circle", 'cx="36" cy="32" r="12"', "p", 2.4),
   ("path", 'd="M24 30a12 12 0 0 1 24 0z"', "y", 2.2),
   ("rect", 'x="44" y="26" width="15" height="5" rx="2.5"', "y", 2.2)] + face(34, 12)),
 "girl": ("faces", ["girl", "child", "kid", "daughter", "people"], [
   ("circle", 'cx="18" cy="31" r="7"', "o", 2.2),
   ("circle", 'cx="54" cy="31" r="7"', "o", 2.2),
   ("path", 'd="M17 63c2-10 9-15 19-15s17 5 19 15z"', "o", 2.4),
   ("circle", 'cx="36" cy="32" r="12"', "p", 2.4),
   ("path", 'd="M24.200 30a12 12 0 0 1 23.600 0c-6 0-10-2-11.800-5-1.800 3-5.800 5-11.800 5z"'.replace("00 ", " ").replace("800", "8"), "o", 2.2),
   ("circle", 'cx="24.5" cy="27" r="2.4"', "y", 1.6),
   ("circle", 'cx="47.5" cy="27" r="2.4"', "y", 1.6)] + face(34, 12)),
 "water": ("symbols", ["water", "glass", "drink", "thirsty"], [
   ("path", 'd="M18 10h36l-5 52H23z"', "l", 2.4),
   ("path", 'd="M19.700 28c5-3 9 3 16.300 0s11-3 16.300 0L49 62H23z"'.replace("00 ", " ").replace("00s", "s").replace("300L", "3L"), "s", 2.2),
   ("path", 'd="M28 38l1.5 14"', "n", 2.2, "l")]),
 "bread": ("symbols", ["bread", "loaf", "toast", "bakery", "food"], [
   ("path", 'd="M10 28c0-9 10-14 26-14s26 5 26 14c0 4-2 7-5 8v20a4 4 0 0 1-4 4H19a4 4 0 0 1-4-4V36c-3-1-5-4-5-8z"', "o", 2.4),
   ("path", 'd="M18 28c0-5 7-8 18-8s18 3 18 8c0 3-2 4-4 5v19H22V33c-2-1-4-2-4-5z"', "l", 1.8),
   ("path", 'd="M30 32h0M40 38h0M32 44h0"', "n", 2.6, "o")]),
 "apple": ("symbols", ["apple", "fruit", "food", "snack"], [
   ("path", 'd="M36 25c-6-5-21-4-21 12 0 13 9 25 16 25 2 0 3.500-1 5-1s3 1 5 1c7 0 16-12 16-25 0-16-15-17-21-12z"'.replace("500", "5"), "o", 2.4),
   ("path", 'd="M36 25c0-5 1-9 4-13"', "n", 2.6),
   ("path", 'd="M41 16c3-6 9-8 15-7-1 6-6 10-15 7z"', "g", 2),
   ("path", 'd="M23 36c0-4 2-6 5-7"', "n", 2.4, "l")]),
 "room": ("places", ["room", "bedroom", "hotel", "bed", "home"], [
   ("rect", 'x="8" y="10" width="56" height="52" rx="5"', "l", 2.4),
   ("rect", 'x="40" y="18" width="16" height="14" rx="2"', "s", 2),
   ("path", 'd="M48 18v14M40 25h16"', "n", 1.8),
   ("path", 'd="M14 34v22M14 54h44"', "n", 2.6),
   ("rect", 'x="14" y="42" width="44" height="12" rx="3"', "o", 2.4),
   ("rect", 'x="17" y="35" width="13" height="8" rx="3"', "p", 2),
   ("path", 'd="M58 54v4M14 54v4"', "n", 2.6)]),
 "phone": ("computing", ["phone", "mobile", "smartphone", "call", "telephone"], [
   ("rect", 'x="20" y="6" width="32" height="60" rx="7"', "o", 2.4),
   ("rect", 'x="25" y="14" width="22" height="38" rx="2"', "l", 2),
   ("path", 'd="M33 59h6"', "n", 2.6),
   ("path", 'd="M30 24h12M30 31h8"', "n", 2.2, "s")]),
 "dog": ("symbols", ["dog", "puppy", "pet", "animal"], [
   ("path", 'd="M20 22c0-7 7-12 16-12s16 5 16 12v14c0 13-7 22-16 22s-16-9-16-22z"', "p", 2.4),
   ("path", 'd="M22 14c-8-3-14 2-14 11 0 9 3 16 8 16 4 0 5-5 5-12z"', "o", 2.4),
   ("path", 'd="M50 14c8-3 14 2 14 11 0 9-3 16-8 16-4 0-5-5-5-12z"', "o", 2.4),
   ("ellipse", 'cx="36" cy="44" rx="10" ry="8"', "l", 2),
   ("path", 'd="M32 39h8l-4 4.500z"'.replace("500", "5"), "d", 2),
   ("path", 'd="M36 44v3c-1.500 2-4 2-5 0M36 47c1.500 2 4 2 5 0"'.replace("500", "5"), "n", 1.8),
   ("path", 'd="M29 28h0M43 28h0"', "n", 3.2)]),
 "cat": ("symbols", ["cat", "kitten", "pet", "animal"], [
   ("path", 'd="M14 12l13 9c6-2 12-2 18 0l13-9v26c0 13-10 22-22 22S14 51 14 38z"', "o", 2.4),
   ("path", 'd="M19 20l5 4M53 20l-5 4"', "n", 2, "l"),
   ("path", 'd="M28 34h0M44 34h0"', "n", 3.2),
   ("path", 'd="M33 41h6l-3 3.500z"'.replace("500", "5"), "p", 1.8),
   ("path", 'd="M36 45v2c-1.500 2-4 2-5 0M36 47c1.500 2 4 2 5 0"'.replace("500", "5"), "n", 1.8),
   ("path", 'd="M24 43l-14-3M24 47l-13 3M48 43l14-3M48 47l13 3"', "n", 1.8)]),
 "train": ("places", ["train", "rail", "railway", "station", "transport"], [
   ("path", 'd="M26 54l-9 11M46 54l9 11M20 61h32"', "n", 2.4),
   ("rect", 'x="14" y="9" width="44" height="45" rx="10"', "o", 2.4),
   ("rect", 'x="21" y="17" width="30" height="15" rx="3"', "l", 2),
   ("path", 'd="M14 39h44"', "n", 2),
   ("circle", 'cx="24" cy="46" r="3"', "y", 1.8),
   ("circle", 'cx="48" cy="46" r="3"', "y", 1.8),
   ("path", 'd="M32 9V6h8v3"', "n", 2.2)]),
 "street": ("places", ["street", "road", "avenue", "way", "town"], [
   ("rect", 'x="6" y="14" width="18" height="34" rx="2"', "o", 2.4),
   ("path", 'd="M12 22h0M18 22h0M12 30h0M18 30h0"', "n", 3, "l"),
   ("rect", 'x="47" y="22" width="18" height="26" rx="2"', "p", 2.4),
   ("path", 'd="M53 30h0M59 30h0M53 38h0M59 38h0"', "n", 3, "o"),
   ("path", 'd="M29 30h14l19 34H10z"', "l", 2.4),
   ("path", 'd="M36 35v4M36 44v6M36 55v7"', "n", 2.8, "o")]),
 "arrow-left": ("interface", ["arrow", "left", "back", "previous", "direction"], [
   ("path", 'd="M58 36H22"', "n", 2.8),
   ("path", 'd="M34 22L18 36l16 14"', "o", 2.4)]),
 "ticket": ("symbols", ["ticket", "pass", "travel", "admission", "fare"], [
   ("path", 'd="M8 20h56v10a6 6 0 0 0 0 12v10H8V42a6 6 0 0 0 0-12z"', "o", 2.4),
   ("path", 'd="M46 24v4M46 34v4M46 44v4"', "n", 2.4),
   ("path", 'd="M19 31h18M19 41h12"', "n", 2.6, "l"),
   ("path", 'd="M55 33v6"', "n", 2.6, "l")]),
 "bathroom": ("places", ["bathroom", "toilet", "restroom", "wc", "lavatory"], [
   ("rect", 'x="12" y="8" width="16" height="32" rx="3"', "l", 2.4),
   ("rect", 'x="17" y="13" width="6" height="4" rx="2"', "o", 1.8),
   ("path", 'd="M24 40h36c0 9-6 16-15 16H36c-7 0-12-7-12-16z"', "l", 2.4),
   ("path", 'd="M35 56h12l2 8H33z"', "l", 2.4),
   ("rect", 'x="22" y="35" width="40" height="7" rx="3.5"', "o", 2.4)]),
}


def el(tag, attrs, role, sw, srole="d", line=False):
    if line:
        fill = 'fill="currentColor"' if role == "d" else ""
        stroke = f'stroke="currentColor" stroke-width="{sw}"' if sw else ""
    else:
        fill = f'fill="{FILL[role]}"' if role != "n" else ""
        stroke = f'stroke="{FILL[srole]}" stroke-width="{sw}"' if sw else ""
    assert fill or stroke, (tag, attrs)  # nothing may vanish in either variant
    return "  <" + " ".join(p for p in (tag, attrs, fill, stroke) if p) + "/>"


def svg(items, line):
    head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72" fill="none" stroke-linecap="round" stroke-linejoin="round">'
    return "\n".join([head] + [el(*i, line=line) for i in items] + ["</svg>"])


if __name__ == "__main__":
    root = Path(sys.argv[1])
    raw = (root / "orangemoji.json").read_text()
    catalog = [c for c in json.loads(raw) if c["name"] not in ICONS]
    for name, (category, tags, items) in ICONS.items():
        color, line = svg(items, False), svg(items, True)
        (root / "icons/color" / f"{name}.svg").write_text(color)
        (root / "icons/line" / f"{name}.svg").write_text(line)
        catalog.append({"name": name, "category": category, "tags": tags, "color": color, "line": line})
    (root / "orangemoji.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""))
    page = (root / "index.html").read_text()
    page, n1 = re.subn(r"(?m)^const ICONS = \[.*\];$", lambda m: "const ICONS = " + json.dumps(catalog) + ";", page)
    page, n2 = re.subn(r'(<b id="count">)\d+(</b>)', rf"\g<1>{len(catalog)}\g<2>", page)
    assert n1 == 1 and n2 == 1, (n1, n2)
    (root / "index.html").write_text(page)
    print(len(ICONS), "icons written;", len(catalog), "total")
