# Inky

The official Huge Menace Blender theme

Inky is a dark theme for Blender. Its panels and backgrounds use a narrow range of greys, so the interface stays quiet and your work stands out. The colours that carry meaning, such as the axes, selection, edge marks, keyframes and handles, are balanced to look equally bright and read clearly against the dark.

## Features

- A dark interface with quiet greys for panels and widgets, and clear, readable text
- One accent colour, Blender's own blue, for selections and active items in the interface
- Colours balanced for brightness and saturation across every editor, keeping Blender's familiar hues
- Cameras, lights, empties and measurements that stay visible against the dark 3D Viewport
- A radial vignette behind the 3D Viewport
- A subtle grid in the 3D Viewport
- Darker backgrounds in the editors you work in, such as the UV Editor, Node Editor and Graph Editor
- The same look in every supported Blender version

## Requirements

- Blender 4.5 LTS or newer.

## Installation

### From the Huge Menace Extension Repository

This is the recommended way to install, because Blender then keeps Inky up to date.

1. In Blender, open **Edit › Preferences › Get Extensions**.
2. Open the **Repositories** menu, choose **+**, then **Add Remote Repository**.
3. Enter this URL, turn on **Check for Updates on Startup**, and choose **Create**:

   ```
   https://extensions.hugemenace.co/index.json
   ```

4. Search for **Inky** and choose **Install**.

[Inky's page](https://extensions.hugemenace.co/inky) has the same steps, and [extensions.hugemenace.co](https://extensions.hugemenace.co) lists every Huge Menace extension.

### Offline, from GitHub Releases

1. Download `inky-<version>.zip` from the [latest release](https://github.com/hugemenace/ext_inky/releases/latest), or from [Inky's page](https://extensions.hugemenace.co/inky).
2. In Blender, open **Edit › Preferences › Get Extensions**, open the menu beside **Repositories**, and choose **Install from Disk**.
3. Select the zip you downloaded.

Blender doesn't update an extension installed from disk. Install the next release the same way, or switch to the extension repository.

## Using It

Blender applies Inky as soon as it is installed. To switch between Inky and another theme, open **Edit › Preferences › Themes** and choose a theme from the presets menu at the top. **Blender Dark** is Blender's own theme.

[Inky Automator](https://github.com/hugemenace/ext_inky_automator) is an optional companion add-on. It sets up every 3D Viewport for Inky in one click, with its matcap, cavity and overlays, and adapts the wire and vertex colours as you work, so curves and wireframes stay easy to see against the dark viewport.

## Reporting Issues

Report bugs and request features on the [issue tracker](https://github.com/hugemenace/ext_inky/issues). For a bug, include your Blender version, operating system, a screenshot, and the editor the problem is in.

## Development

```
git clone --recursive https://github.com/hugemenace/ext_inky.git
cd ext_inky
python tooling/bootstrap.py --hook
python tooling/check.py
```

- `--recursive` checks out the `tooling/` submodule, the shared tooling. In a clone made without it, run `git submodule update --init`.
- `bootstrap.py` needs Python 3.14, the version CI uses. It creates `.venv` with the development dependencies, and `--hook` installs a hook that checks commit messages.
- `check.py` runs every check a release needs. The tests and the smoke test need `BLENDER_MIN` and `BLENDER_LATEST` set to Blender 4.5.0 and the latest release. Leave the smoke test out with `--skip smoke`.

The theme is built from two files:

- `tokens.toml` holds the colours, each with a name such as `neutral.panel` or `accent.primary`. Most changes to the look are made here.
- `inky.xml.template` holds every theme setting from Blender 4.5 onwards, with colours written as references to the tokens, such as `{neutral.panel}` or `{neutral.white}26` for a colour with alpha.

`python build_theme.py` writes the theme to `dist/inky.xml`. To try it, open Blender with the built theme loaded, leaving your own preferences untouched:

```
blender --factory-startup --python-expr "import bpy; bpy.ops.script.execute_preset(filepath='dist/inky.xml', menu_idname='USERPREF_MT_interface_theme_presets')"
```

[Inky's page](https://extensions.hugemenace.co/inky) shows the palette and pieces of Blender's interface in the theme's colours, from a copy of the tokens in [ext_repository](https://github.com/hugemenace/ext_repository). After changing `tokens.toml`, update that copy by running this in a checkout of ext_repository:

```
python inky_tokens.py ../ext_inky/tokens.toml
```

## Contributing

Contributions are welcome. Before changing anything, read [AGENTS.md](AGENTS.md) for how this repository fits together, and [tooling/agents/conventions.md](https://github.com/hugemenace/ext_tooling/blob/main/agents/conventions.md) for the style, naming and commit conventions every Huge Menace repository follows. Both apply to people and coding agents alike.

- Open an issue to discuss anything large before starting on it.
- Keep each pull request to one change. Its title is a conventional commit, such as `fix: keep the selection after undo`.

## Supporting Huge Menace

Inky is free and open source. If it saves you time, you can support its development on [Patreon](https://www.patreon.com/hugemenace).

## License

Inky is free software, licensed under the GNU General Public License, version 3 or later. See [LICENSE](LICENSE) and [gpl-3.0.txt](gpl-3.0.txt).
