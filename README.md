# Hue recipes

Community tuning for [Hue](https://github.com/hina-kura49/hue)'s glass icon styles. A **recipe** tells Hue how to
separate one app's glyph (the shape that Clear, Clear Dark and Tinted keep), which style looks best, and small
per-style tweaks. Hue's **Browse recipes** window reads [`index.json`](index.json) from this repository, shows
which of your apps have a recipe, and installs one with a click.

**Recipes are data only.** They contain numbers, colors and short text — no images, no icons, no code, no links
that Hue opens. Hue validates every recipe against [`schema/recipe.schema.json`](schema/recipe.schema.json),
checks its size (32 KB at most) and its SHA-256 from the index before using it.

## Contribute a recipe

1. In Hue, click an app, open **Tune**, and adjust the glyph until it looks right (the preview updates live).
2. Click **Export recipe…**. You get `<bundle id>.json`.
3. Fork this repository and add the file as `recipes/<bundle id>.json` (the name must match `bundleID`).
4. Fill in `name`, `author` (your name or GitHub handle) and a short `notes` line saying what you changed and why.
   When you change an existing recipe, raise its `revision` by one so Hue offers the update.
5. Run the check (optional — CI runs it on every pull request):

   ```sh
   pip install jsonschema
   python3 scripts/build_index.py      # validates every recipe and rebuilds index.json
   ```

6. Open a pull request with the recipe and the rebuilt `index.json`. Please say which Hue version and macOS you
   tested with. One app per pull request keeps reviews quick.

### What reviewers check

- The file passes the schema (CI) and the name matches the bundle ID.
- The tuning really helps: a before/after screenshot in the pull request is welcome. Screenshots are only for the
  review; they are not stored in this repository.
- The notes are plain, short and in English (other languages are fine in addition).
- Nothing in it is an image, a URL to fetch or anything executable. The schema already rejects unknown fields.

## Format in short

```json
{
  "schema": 1,
  "bundleID": "com.example.Notes",
  "name": "Notes",
  "author": "your-handle",
  "minHueVersion": "1.1.0",
  "revision": 1,
  "notes": "The white page is the glyph; the blue plate is left out.",
  "glyph": { "source": "color", "color": "#FFFFFF", "tolerance": 0.25, "padding": 0.04 },
  "recommended": { "style": "clear", "material": "fluted" },
  "styles": { "tinted": { "color": "#FFB340" } }
}
```

| Field | Meaning |
| --- | --- |
| `glyph.source` | `auto` (Hue's separation), `color` (pixels near `glyph.color`), `luminance` (the brightest parts), `alpha` (the icon's own shape) |
| `glyph.threshold` | How different from the background a pixel must be to count as glyph (`auto`; 0.05–0.9, default 0.28) |
| `glyph.inset` | Border of the icon to ignore, as a fraction of the icon (0–0.3) — useful for frames and glowing rims |
| `glyph.padding` | Extra room around the glyph on the new glass plate (0–0.5) |
| `glyph.tolerance` | How far from `glyph.color` still counts (0.02–0.8) |
| `glyph.region` | Only this part of the icon can be glyph (`x`, `y`, `width`, `height` from 0 to 1, top-left origin); Hue centers it |
| `glyph.invert` | Swap glyph and background |
| `recommended` | The style, theme and glass material that suit the app (Hue shows them as a suggestion) |
| `styles.<style>` | Tweaks for one style: `glyph` overrides, `color`, `material` |

The full description is in Hue's [docs/recipes.md](https://github.com/hina-kura49/hue/blob/main/docs/recipes.md).

## Layout

```
recipes/<bundle id>.json   one recipe per app
schema/recipe.schema.json  JSON Schema (draft 2020-12), the same as Hue's docs/recipes.schema.json
scripts/build_index.py     validates recipes and writes index.json
index.json                 generated; what Hue downloads
.github/workflows/recipes.yml  CI: validate on pull requests, rebuild index.json on main
```

## License

Recipes are contributed under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/): anyone may use them
for anything. App names and bundle IDs belong to their owners; this catalog is not affiliated with them or with
Apple.
