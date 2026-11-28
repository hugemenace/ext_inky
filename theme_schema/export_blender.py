#
#     ▗ ▐▖  ▂▏  ▃▅ ▄▇▛▀▔
#    ▕█▁█▏▟▘▓▌▗▓▀▁ █▙▅▏
#    ▟█▜▓▕█▕█▘▓▘▝▒▏█▒▃▄▖ ▂           ▁  ▂▂▃▅▆▇▛
#    ▟▌▟▌▕█▓▀ ▜▅▆▛ ▀▀▔▔ ▟▓▏  ▅▅   ▄▇█▓▀▐██▛▀▀▔
#    ▔▏▓▘▕▃   ▁▂▂▄▄ ▃  ▗█▛  ▟█▓ ▕██▀▔  ▓█▂▃▖
#   ▗▆▖  ▓█▏▗▇█▒▛▀▔▐█▙ ▟▓▏ ▟█▜█▂▟█▏    ██▀▀▔
#   ███▏▟██▏▟█▒▂▂  ▓██▌█▛▗▆███▒▛▜█▄▂▂▃▃█▙▄▄▄▄▏
#  ▗██▒▓███▏██▓▛▘ ▕█████▌▐█▀▔▐█▙ ▀▜▓▛▀▔▀▀▀▀▔▔
#  ▟█▘██▛▓█▏█▙▂▂▃▃▕██░██▏▝▘  ▕██
#  █▌ ▝▘ ██▏▜▛▛▀▀▔ ▔▔ ▐█▏
#  ▝▏    ▜█▖
#        ▝█▏
#
# Inky: Dark UI theme with muted gray tones and balanced colors
# Copyright (C) 2026 Tristan S. & Ian J. (Huge Menace)
# ~~~


import sys
import bpy

from pathlib import Path
from bl_ui.space_userpref import USERPREF_MT_interface_theme_presets

# Blender 5.0 renamed `rna_xml` to `_rna_xml`. Neither module has stubs.
try:
    import _rna_xml as rna_xml  # pyright: ignore[reportMissingImports]
except ImportError:
    import rna_xml  # pyright: ignore[reportMissingImports]


# Blender passes the arguments after `--` through to the script. The first is the folder
# to export into, and the second, if given, is a theme XML to load before the export.
def main() -> None:
    arguments = sys.argv[sys.argv.index("--") + 1 :]
    folder = Path(arguments[0])

    if len(arguments) > 1:
        bpy.ops.script.execute_preset(filepath=arguments[1], menu_idname=USERPREF_MT_interface_theme_presets.__name__)

    version = ".".join(str(part) for part in bpy.app.version)
    output = str(folder / f"{version}.xml")
    rna_xml.xml_file_write(bpy.context, output, USERPREF_MT_interface_theme_presets.preset_xml_map)


main()
