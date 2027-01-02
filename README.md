# OrangeEmoji

Open icons for designers, developers and everyone else. An OrangeSoft project.

Site: https://orangemoji.uk
Package: https://www.npmjs.com/package/orangemoji

## Use

```bash
npm install orangemoji
```

Import files through your bundler (Vite, webpack):

```jsx
import bookUrl from "orangemoji/icons/color/book.svg";

<img src={bookUrl} width={32} height={32} alt="" />
```

CDN:

```html
<img src="https://cdn.jsdelivr.net/npm/orangemoji@1/icons/color/book.svg" width="32" height="32" alt="" />
```

Line icons live in `icons/line/` and use `currentColor`. That only works when the SVG is inline in your page; inside an `<img>` they draw black. To tint one from a URL, use it as a mask:

```html
<span style="display:inline-block; width:24px; height:24px; background:#E85D04;
  mask:url(https://orangemoji.uk/icons/line/terminal.svg) center / contain no-repeat"></span>
```

## License

CC BY 4.0. Credit OrangeEmoji / OrangeSoft. See LICENSE.txt.

## Business and transport icons (Oct 2026)

Twenty-two icons were added for OrangeSoft's ERP modules (fleet, trips, HR, payments, site builder, traceability):
`truck`, `route`, `wrench`, `person`, `people`, `calendar`, `document`, `layout`, `form`, `inbox`, `rocket`,
`no-entry`, `eye-off`, `archive`, `clock`, `history`, `shield`, `building`, `fuel`, `wallet`, `map`, `dashboard`.
They follow the set's rules (72×72, orange `#E85D04` fills, `#1C1917` outlines, `#FFF6EE` highlights; line variants
in `currentColor`) and are produced by `scripts/add-business-icons.py`, which also appends them to `orangemoji.json`.
Not yet published to npm; publishing is the owner's decision.

## Lesson-word icons (Dec 2026)

Nineteen icons for the StoryLingo beginner lesson words, drawn to the same rules as the rest of the set
(72×72 grid, round caps and joins, `#1C1917` outlines, fills from the set's existing palette; line variants
in `currentColor`). File name → lesson word:

| file | word | | file | word |
| --- | --- | --- | --- | --- |
| `hello.svg` | hello | | `room.svg` | room |
| `goodbye.svg` | goodbye | | `phone.svg` | phone |
| `please.svg` | please | | `dog.svg` | dog |
| `man.svg` | man | | `cat.svg` | cat |
| `woman.svg` | woman | | `train.svg` | train |
| `boy.svg` | boy | | `street.svg` | street |
| `girl.svg` | girl | | `arrow-left.svg` | left |
| `water.svg` | water | | `ticket.svg` | ticket |
| `bread.svg` | bread | | `bathroom.svg` | bathroom |
| `apple.svg` | apple | | | |

Each is in `icons/color/` and `icons/line/` and in `orangemoji.json`. `left` is drawn as an arrow and named
`arrow-left.svg` to match the set's existing `arrow-right`.

Scripts (standard library Python, no dependencies):

```bash
python3 scripts/add-learn-icons.py .    # regenerate the 19 icons, the catalogue and the site page
python3 scripts/validate-icons.py .     # check files, catalogue, site page, palette and naming
```

Not yet published to npm; publishing is the owner's decision.

## Comic characters (Jan 2027)

`comics/` holds the characters, objects and backgrounds of the StoryLingo comics, to be used again in every new comic. They are not
part of the icon set, its npm package or its licence; see `comics/README.md`.
