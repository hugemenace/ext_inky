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
# Inky: The official Huge Menace Blender theme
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


# Blender passes the arguments after `--` through to the script. The one argument is the folder to export into.
def main() -> None:
    folder = Path(sys.argv[sys.argv.index("--") + 1])
    version = ".".join(str(part) for part in bpy.app.version)
    output = str(folder / f"{version}.xml")
    rna_xml.xml_file_write(bpy.context, output, USERPREF_MT_interface_theme_presets.preset_xml_map)


main()
