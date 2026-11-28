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
import argparse

from pathlib import Path
from tooling.lib.exit_codes import SUCCESS, FAILURE
from theme_build.build import BuildError, build, load_tokens


ROOT = Path(__file__).resolve().parent
TOKENS = ROOT / "tokens.toml"
TEMPLATE = ROOT / "inky.xml.template"
OUTPUT = ROOT / "dist" / "inky.xml"


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=f"Write the theme XML from {TEMPLATE.name}, with each token reference replaced by its colour.",
    )
    parser.add_argument("--output", type=Path, default=OUTPUT, help="The file to write. Defaults to dist/inky.xml.")

    return parser.parse_args()


def main() -> int:
    arguments = _parse_arguments()

    try:
        built = build(TEMPLATE.read_text(encoding="utf-8"), load_tokens(TOKENS))
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        arguments.output.write_text(built.xml, encoding="utf-8")
    except (BuildError, OSError) as error:
        print(f"build_theme: {error}", file=sys.stderr)

        return FAILURE

    for token in built.unused:
        print(f"build_theme: {token} is not used in {TEMPLATE.name}", file=sys.stderr)

    print(f"Wrote {arguments.output}")

    return SUCCESS


if __name__ == "__main__":
    sys.exit(main())
