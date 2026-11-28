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


import re
import tomllib
import xml.etree.ElementTree as ElementTree

from pathlib import Path
from dataclasses import dataclass

from .colour import ColourError, oklch_to_hex


REFERENCE = re.compile(r"\{(?P<token>[a-z_]+\.[a-z0-9_]+)\}")
# Blender writes each colour as `#rrggbb`, or `#rrggbbaa` if the colour has alpha.
THEME_COLOUR = re.compile(r"#[0-9a-f]{6}(?:[0-9a-f]{2})?")


class BuildError(Exception):
    pass


@dataclass(frozen=True)
class Built:
    xml: str
    unused: list[str]


def load_tokens(path: Path) -> dict[str, str]:
    try:
        with path.open("rb") as file:
            groups = tomllib.load(file)
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise BuildError(f"cannot read {path.name}: {error}") from error

    tokens: dict[str, str] = {}

    for group, table in groups.items():
        if not isinstance(table, dict):
            raise BuildError(f"{path.name}: {group} is not a table of colours")

        for name, value in table.items():  # pyright: ignore[reportUnknownVariableType]
            if not isinstance(value, str):
                raise BuildError(f"{path.name}: {group}.{name} is not an oklch(L C H) colour")

            try:
                tokens[f"{group}.{name}"] = oklch_to_hex(value)
            except ColourError as error:
                raise BuildError(f"{path.name}: {group}.{name} {error}") from error

    return tokens


def build(template: str, tokens: dict[str, str]) -> Built:
    used: set[str] = set()
    unknown: set[str] = set()

    def replace(match: re.Match[str]) -> str:
        token = match["token"]

        if token not in tokens:
            unknown.add(token)

            return match[0]

        used.add(token)

        return tokens[token]

    xml = REFERENCE.sub(replace, template)

    if unknown:
        raise BuildError(f"the template refers to tokens that are not defined: {', '.join(sorted(unknown))}")

    _check(xml)

    return Built(xml, [token for token in tokens if token not in used])


def _check(xml: str) -> None:
    try:
        root = ElementTree.fromstring(xml)
    except ElementTree.ParseError as error:
        raise BuildError(f"the template is not valid XML: {error}") from error

    for element in root.iter():
        for name, value in element.attrib.items():
            if "{" in value or "}" in value:
                raise BuildError(f"{element.tag}.{name} has a reference not written as {{group.name}}: {value}")

            if value.startswith("#") and not THEME_COLOUR.fullmatch(value):
                raise BuildError(f"{element.tag}.{name} is not a #rrggbb or #rrggbbaa colour: {value}")
