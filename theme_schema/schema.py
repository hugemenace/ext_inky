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


import subprocess
import xml.etree.ElementTree as ElementTree

from pathlib import Path
from dataclasses import dataclass
from tooling.lib.versions import Version, VersionError, parse_version


EXPORT_SCRIPT = Path(__file__).with_name("export_blender.py")


class SchemaError(Exception):
    pass


@dataclass(frozen=True)
class Schema:
    version: Version
    # Each property path maps to its value as the XML writes it. A path to a
    # nested struct maps to the struct's type name, written as `<ThemeView3D>`.
    entries: dict[str, str]


@dataclass(frozen=True)
class Pair:
    old: str
    new: str


@dataclass(frozen=True)
class Change:
    path: str
    old: str
    new: str


@dataclass(frozen=True)
class Changes:
    older: Version
    newer: Version
    removed: list[str]
    added: list[str]
    renamed: list[Pair]
    moved: list[Pair]
    retyped: list[Change]
    defaults: list[Change]


def export(blender: str, folder: Path, theme: Path | None = None) -> Path:
    command = [
        blender,
        "--background",
        "--factory-startup",
        "--python-exit-code",
        "1",
        "--python",
        str(EXPORT_SCRIPT),
        "--",
        str(folder),
        *([str(theme)] if theme is not None else []),
    ]

    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
    except OSError as error:
        raise SchemaError(f"cannot run {blender}: {error}") from error

    exported = list(folder.glob("*.xml"))

    if result.returncode != 0 or len(exported) != 1:
        raise SchemaError(f"{blender} did not export its theme:\n{(result.stdout + result.stderr).rstrip()}")

    return exported[0]


def read_schema(path: Path) -> Schema:
    try:
        version = parse_version(path.stem)
    except VersionError as error:
        raise SchemaError(f"cannot read {path.name}: {error}") from error

    return Schema(version, read_entries(path))


def read_entries(path: Path) -> dict[str, str]:
    try:
        root = ElementTree.parse(path).getroot()
    except (ElementTree.ParseError, OSError) as error:
        raise SchemaError(f"cannot read {path.name}: {error}") from error

    entries: dict[str, str] = {}

    for struct in root:
        entries[struct.tag] = f"<{struct.tag}>"
        _flatten(struct, struct.tag, entries)

    return entries


def _flatten(struct: ElementTree.Element, path: str, entries: dict[str, str]) -> None:
    for name, value in struct.attrib.items():
        entries[f"{path}.{name}"] = value

    # The XML writes a pointer and a collection the same way, as an element named after the property that holds one
    # element per struct. Every collection in a theme has more than one item, so a single struct is read as a pointer.
    for holder in struct:
        items = list(holder)

        for index, item in enumerate(items):
            item_path = f"{path}.{holder.tag}" if len(items) == 1 else f"{path}.{holder.tag}[{index}]"
            entries[item_path] = f"<{item.tag}>"
            _flatten(item, item_path, entries)


def is_struct(value: str) -> bool:
    return value.startswith("<")


def parent_path(path: str) -> str:
    return path.rpartition(".")[0]


def property_name(path: str) -> str:
    return path.rpartition(".")[2]


def count_properties(entries: dict[str, str], path: str) -> int:
    return sum(1 for key, value in entries.items() if key.startswith(f"{path}.") and not is_struct(value))


def compare(older: Schema, newer: Schema) -> Changes:
    every_removed = [path for path in older.entries if path not in newer.entries]
    every_added = [path for path in newer.entries if path not in older.entries]
    removed = _outermost(every_removed)
    added = _outermost(every_added)
    renamed = _renames(older, newer, removed, added)
    old_names = {rename.old for rename in renamed}
    new_names = {rename.new for rename in renamed}
    moved = _moves(
        [path for path in every_removed if path not in old_names and not is_struct(older.entries[path])],
        [path for path in every_added if path not in new_names and not is_struct(newer.entries[path])],
    )
    old_names |= {move.old for move in moved}
    retyped: list[Change] = []
    defaults: list[Change] = []

    for path, old in older.entries.items():
        new = newer.entries.get(path)

        if new is None or new == old:
            continue

        if is_struct(old) or is_struct(new):
            retyped.append(Change(path, old, new))
        else:
            defaults.append(Change(path, old, new))

    return Changes(
        older=older.version,
        newer=newer.version,
        removed=[path for path in removed if path not in old_names],
        added=[path for path in added if path not in new_names],
        renamed=renamed,
        moved=moved,
        retyped=retyped,
        defaults=defaults,
    )


# If a path's parent struct is also in the list, the path is left out,
# so a new struct is reported once, not once per property inside it.
def _outermost(paths: list[str]) -> list[str]:
    included = set(paths)

    return [path for path in paths if not any(parent in included for parent in _ancestors(path))]


def _ancestors(path: str) -> list[str]:
    parts = path.split(".")

    return [".".join(parts[:end]) for end in range(1, len(parts))]


# Blender gives no record of a renamed property, so a rename is guessed. If a removed property and an added
# property are in the same struct and have the same default, they are paired. If several properties in that struct
# share the default, a pair also needs one name to contain the other, and that pair must be the only one that does.
def _renames(older: Schema, newer: Schema, removed: list[str], added: list[str]) -> list[Pair]:
    candidates: dict[tuple[str, str], tuple[list[str], list[str]]] = {}

    for path in removed:
        if not is_struct(older.entries[path]):
            candidates.setdefault((parent_path(path), older.entries[path]), ([], []))[0].append(path)

    for path in added:
        if not is_struct(newer.entries[path]):
            candidates.setdefault((parent_path(path), newer.entries[path]), ([], []))[1].append(path)

    renames: list[Pair] = []

    for old_paths, new_paths in candidates.values():
        if len(old_paths) == 1 and len(new_paths) == 1:
            renames.append(Pair(old_paths[0], new_paths[0]))
            continue

        for new_path in new_paths:
            similar = [old_path for old_path in old_paths if _names_overlap(old_path, new_path)]

            if len(similar) != 1:
                continue

            if [path for path in new_paths if _names_overlap(similar[0], path)] == [new_path]:
                renames.append(Pair(similar[0], new_path))

    return renames


# If a property moves to another struct, its default may differ from where it was, so a move is matched on the
# property name alone. A removed property is paired with an added one only if no other added property has that name.
def _moves(removed: list[str], added: list[str]) -> list[Pair]:
    added_by_name: dict[str, list[str]] = {}

    for path in added:
        added_by_name.setdefault(property_name(path), []).append(path)

    moves: list[Pair] = []

    for path in removed:
        matches = added_by_name.get(property_name(path), [])

        if len(matches) == 1:
            moves.append(Pair(path, matches[0]))

    return moves


def _names_overlap(first: str, second: str) -> bool:
    first_name = property_name(first)
    second_name = property_name(second)

    return first_name in second_name or second_name in first_name


# The same struct type holds the settings of many editors and widgets, so one change to that type is listed once per
# place it is used. Paths are grouped by their parent struct's type and their property name to list that change once.
def group_by_struct(entries: dict[str, str], paths: list[str]) -> list[tuple[str, list[str]]]:
    groups: dict[str, list[str]] = {}

    for path in paths:
        parent_type = entries.get(parent_path(path), "<>").strip("<>")
        groups.setdefault(f"{parent_type}.{property_name(path)}", []).append(path)

    return list(groups.items())
