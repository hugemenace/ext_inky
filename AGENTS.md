# Inky

A dark theme for Blender, with quiet greys and colours balanced in OKLCH. The theme XML is built from a template and a file of named colours, so a colour is changed in one place and every setting that uses it follows.

The shared conventions in `tooling/agents/conventions.md` apply here too. Read them before changing anything:

@tooling/agents/conventions.md


## Layout

```
ext_inky/
├── blender_manifest.toml     a theme extension: type = "theme"
├── ext.toml                  year, the files the zip includes, and the built theme as a generated file
├── tokens.toml               the colours, by group and name
├── inky.xml.template         every theme setting from Blender 4.5 onwards, with colours as token references
├── build_theme.py            writes dist/inky.xml from the template and tokens; the pre_build
├── theme_build/              the OKLCH conversion, the token substitution and its checks
├── diff_theme_schema.py      lists what changed in the theme settings between Blender versions
├── theme_schema/             exports Blender's theme, reads it as property paths, and compares two versions
├── tests/                    pytest, the Blender tests
└── tooling/                  ← ext_tooling (submodule, never shipped)
```


## Rules for This Repository

- **The built theme is not tracked.** `dist/inky.xml` is build output. `package.py` runs `build_theme.py` before each package and adds the file to the zip as `inky.xml`, because `ext.toml` lists it under `generated`. Blender only finds a theme file at the top of the installed extension.
- **Colours go through tokens.** A reference is written `{group.name}`, and can be followed by two hex digits of alpha, as in `{neutral.white}26`. Each token is an OKLCH colour, `oklch(L C H)`, which the build converts to `#rrggbb`, lowering the chroma of a colour outside sRGB until it fits. The build fails on a reference to a token that does not exist, and warns about a token that nothing uses.
  - `neutral` is the grey scale. Every grey in the template is one of its steps.
  - `editor`, `accent` and `viewport` cover the editor backgrounds, the blue accent, and the 3D Viewport's vignette and grid.
  - The hue groups, `red` to `magenta`, hold every colour that carries a meaning, such as the axis colours, selection, edge marks and handle types. Each hue has the same tiers, from `pale` to `deep`, and a tier has one lightness and chroma across the hues, so colours in the same role look equally bright. `tokens.toml` lists what each tier is for. Yellow and red are offset from each tier by a fixed amount, and a test checks that every hue stays in step.
  - `icon`, `node`, `sequencer`, `collection`, `strip` and `bone` are sets of categories. Each keeps Blender's hue for every entry, with one lightness and chroma for the set.
  - A few colours stay literal on purpose: face orientation, the UV stitch preview, and generated keyframes.
  - A setting that only one place needs, such as the 3D Viewport's vertex size or the grid's axis brightness, is a literal value in the template, not a token.
- **The template covers every supported version at once.** Blender skips a setting it does not have, and prints a line for each attribute it does not recognise. So the template holds both names of a setting that a version renamed or moved, and both point to the same token. Blender 5.0, for example, moved the handle colours from each editor to `Theme.common.curves`.
- **New Blender versions.** Run `python diff_theme_schema.py <blender> …` with the newest supported Blender and the one before it to list the settings each version added, removed, renamed or moved. Add each new setting to the template, keeping the old name for the versions that still use it.
- **Inky's page on the extension repository shows the tokens.** Its palette and the pieces of Blender's interface around its heading are drawn from a copy of the tokens in `ext_repository`. After changing `tokens.toml`, run `python inky_tokens.py <path to ext_inky>/tokens.toml` in `ext_repository` and commit the JSON it writes there. If a change gives a setting the page draws a different token, update the reference in `ext_repository`'s `InkyInterface.astro` too.
- **Inky Automator copies a few colours.** The companion add-on's `modules/config/theme.py`, in `ext_inky_automator`, holds the `#rrggbb` values the build writes for `neutral.shadow`, `neutral.text_dim` and `neutral.white`, and the tokens the template gives the 3D Viewport's `wire`, `wire_edit` and `vertex`. If a change alters any of those values, or which token one of those settings uses, update `ext_inky_automator` too.
- **The template keeps Blender's export layout:** one attribute per line, two spaces of indent per level, and each element named after its struct type, as `rna_xml` writes it. That keeps a diff to one line per changed setting.


## Testing

- **Pytest** covers the schema reading and comparison, and the token build: substitution, alpha, and each error.
- **The Blender tests** run if `BLENDER_MIN` or `BLENDER_LATEST` is set. `tests/test_build.py` builds the theme, loads it into each Blender, exports the theme again, and checks that every setting that version has came out with the value in the built XML. This is what shows that the settings for both old and new versions apply.
- **The smoke test** installs the zip into a throwaway profile on both Blenders, applies the theme the way Blender's extension system does, and checks that it becomes the current theme.
- **Checked by hand:** how the theme looks. Load `dist/inky.xml` as the README describes, and look at the editors a change touches.
