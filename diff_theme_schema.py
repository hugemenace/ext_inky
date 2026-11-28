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
import shutil
import argparse
import tempfile

from pathlib import Path
from itertools import pairwise
from tooling.lib.exit_codes import SUCCESS, FAILURE, USAGE_ERROR
from theme_schema.schema import (
    Pair, Schema, Changes, SchemaError, export, compare, is_struct, read_schema, group_by_struct, count_properties,
)


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Export the default theme from each Blender given and list what changed in the theme XML between each "
            "version and the next: removed, added and renamed properties, and structs whose type changed."
        ),
    )
    parser.add_argument("blenders", nargs="+", help="The Blender executables to compare, in any order.")
    parser.add_argument("--defaults", action="store_true", help="Also list the properties whose default changed.")
    parser.add_argument("--keep", type=Path, help="A folder to copy each version's exported theme XML into.")

    return parser.parse_args()


def _describe(entries: dict[str, str], path: str) -> str:
    value = entries[path]

    if is_struct(value):
        return f"{path} {value}, {count_properties(entries, path)} properties"

    return f"{path} = {value}"


def _describe_groups(entries: dict[str, str], paths: list[str]) -> list[str]:
    lines: list[str] = []

    for key, group in group_by_struct(entries, paths):
        if len(group) == 1:
            lines.append(_describe(entries, group[0]))
        else:
            lines.append(f"{key}, in {len(group)} places such as {_describe(entries, group[0])}")

    return lines


def _describe_moves(moves: list[Pair]) -> list[str]:
    sources: dict[str, list[str]] = {}

    for move in moves:
        sources.setdefault(move.new, []).append(move.old)

    return [f"{', '.join(old_paths)} -> {new_path}" for new_path, old_paths in sources.items()]


def _section(title: str, lines: list[str]) -> list[str]:
    if not lines:
        return []

    return [f"  {title} ({len(lines)})", *(f"    {line}" for line in lines)]


def _report(older: Schema, newer: Schema, changes: Changes, defaults: bool) -> list[str]:
    lines = [
        *_section("Removed", _describe_groups(older.entries, changes.removed)),
        *_section("Added", _describe_groups(newer.entries, changes.added)),
        *_section("Likely renamed", [f"{rename.old} -> {rename.new}" for rename in changes.renamed]),
        *_section("Likely moved", _describe_moves(changes.moved)),
        *_section("Struct type changed", [f"{change.path} {change.old} -> {change.new}" for change in changes.retyped]),
    ]

    if defaults:
        lines += _section(
            "Default changed", [f"{change.path} {change.old} -> {change.new}" for change in changes.defaults],
        )

    heading = f"{changes.older} -> {changes.newer}"

    return [heading, *(lines or ["  No changes"])]


def _summary(schemas: list[Schema]) -> str:
    paths = [{path for path, value in schema.entries.items() if not is_struct(value)} for schema in schemas]
    shared = set.intersection(*paths)
    every = set.union(*paths)

    return f"{len(shared)} of {len(every)} properties are in every version"


def main() -> int:
    arguments = _parse_arguments()
    schemas: list[Schema] = []

    try:
        with tempfile.TemporaryDirectory() as temporary:
            for index, blender in enumerate(arguments.blenders):
                folder = Path(temporary) / str(index)
                folder.mkdir()
                exported = export(blender, folder)
                schemas.append(read_schema(exported))

                if arguments.keep is not None:
                    arguments.keep.mkdir(parents=True, exist_ok=True)
                    shutil.copy(exported, arguments.keep / exported.name)
    except SchemaError as error:
        print(f"diff_theme_schema: {error}", file=sys.stderr)

        return FAILURE
    except OSError as error:
        print(f"diff_theme_schema: {error}", file=sys.stderr)

        return USAGE_ERROR

    schemas.sort(key=lambda schema: schema.version)
    versions = [schema.version for schema in schemas]

    if len(set(versions)) != len(versions):
        print("diff_theme_schema: two of the Blenders given are the same version", file=sys.stderr)

        return USAGE_ERROR

    for older, newer in pairwise(schemas):
        print("\n".join(_report(older, newer, compare(older, newer), arguments.defaults)), end="\n\n")

    print(_summary(schemas))

    return SUCCESS


if __name__ == "__main__":
    sys.exit(main())
