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


import os
import pytest
import tomllib

from pathlib import Path
from tooling.lib.blender_session import BLENDERS, SKIP_REASON
from theme_build.colour import OKLCH, ColourError, oklch_to_hex
from theme_schema.schema import export, is_struct, read_entries
from theme_build.build import Built, BuildError, build, load_tokens


ROOT = Path(__file__).resolve().parents[1]
TOKENS = {"neutral.base": "#131313", "accent.primary": "#4772b3"}
RGB = len("#rrggbb")
HUES = ["red", "orange", "amber", "yellow", "green", "teal", "blue", "purple", "magenta"]
# Yellow looks muddy and red washed out at the same lightness as the other hues, so each is offset from every tier.
LIGHTNESS_OFFSETS = {"yellow": 0.05, "red": -0.03}


# If a colour has no alpha channel, Blender drops the alpha of a `#rrggbbaa` value. A setting that gained an
# alpha channel in a later version is written with alpha, so the older versions export only its first six digits.
def as_loaded(expected: str | None, exported: str) -> str | None:
    if expected is not None and len(exported) == RGB and exported.startswith("#"):
        return expected[:RGB]

    return expected


def write_tokens(folder: Path, text: str) -> Path:
    path = folder / "tokens.toml"
    path.write_text(text, encoding="utf-8")

    return path


def test_tokens_are_read_by_group_and_name(tmp_path: Path) -> None:
    path = write_tokens(
        tmp_path, '[neutral]\nbase = "oklch(0.186 0 0)"\n\n[accent]\nprimary = "oklch(0.551 0.113 258.4)"\n',
    )

    assert load_tokens(path) == TOKENS


def test_a_token_that_is_not_a_colour_is_an_error(tmp_path: Path) -> None:
    path = write_tokens(tmp_path, '[neutral]\nbase = "#131313"\n')

    with pytest.raises(BuildError, match=r"neutral.base is not an oklch\(L C H\) colour"):
        load_tokens(path)


def test_a_token_outside_a_group_is_an_error(tmp_path: Path) -> None:
    path = write_tokens(tmp_path, 'base = "oklch(0.186 0 0)"\n')

    with pytest.raises(BuildError, match="base is not a table of colours"):
        load_tokens(path)


def test_a_grey_has_equal_channels() -> None:
    assert oklch_to_hex("oklch(0.5 0 0)") == "#636363"


def test_a_colour_outside_srgb_keeps_its_lightness_and_hue_and_loses_chroma() -> None:
    assert oklch_to_hex("oklch(0.8 0.3 250)") == oklch_to_hex("oklch(0.8 0.1049 250)")


def test_a_lightness_above_one_is_an_error() -> None:
    with pytest.raises(ColourError, match="lightness above 1"):
        oklch_to_hex("oklch(1.2 0 0)")


def test_references_are_replaced_and_keep_their_alpha() -> None:
    template = '<bpy><Theme back="{neutral.base}" active="{accent.primary}80" factor="0.5"></Theme></bpy>'

    assert build(template, TOKENS) == Built(
        '<bpy><Theme back="#131313" active="#4772b380" factor="0.5"></Theme></bpy>', [],
    )


def test_unused_tokens_are_listed() -> None:
    assert build('<bpy><Theme back="{neutral.base}"></Theme></bpy>', TOKENS).unused == ["accent.primary"]


def test_an_undefined_token_is_an_error() -> None:
    with pytest.raises(BuildError, match="not defined: neutral.missing"):
        build('<bpy><Theme back="{neutral.missing}"></Theme></bpy>', TOKENS)


def test_a_reference_written_wrongly_is_an_error() -> None:
    with pytest.raises(BuildError, match="Theme.back has a reference not written as {group.name}: {base}"):
        build('<bpy><Theme back="{base}"></Theme></bpy>', TOKENS)


def test_a_colour_with_partial_alpha_is_an_error() -> None:
    with pytest.raises(BuildError, match="Theme.back is not a #rrggbb or #rrggbbaa colour: #1313138"):
        build('<bpy><Theme back="{neutral.base}8"></Theme></bpy>', TOKENS)


def test_the_theme_builds_from_its_tokens() -> None:
    built = build((ROOT / "inky.xml.template").read_text(encoding="utf-8"), load_tokens(ROOT / "tokens.toml"))

    assert built.unused == []


# The theme holds the properties of every supported Blender version, and each version loads the ones it has.
def test_each_tier_has_one_lightness_and_chroma_across_the_hues() -> None:
    with (ROOT / "tokens.toml").open("rb") as file:
        groups = tomllib.load(file)

    tiers: dict[str, set[tuple[float, float]]] = {}

    for hue in HUES:
        for tier, value in groups[hue].items():
            match = OKLCH.fullmatch(value)

            assert match is not None
            lightness = round(float(match["lightness"]) - LIGHTNESS_OFFSETS.get(hue, 0), 3)
            tiers.setdefault(tier, set()).add((lightness, float(match["chroma"])))

    assert {tier: len(values) for tier, values in tiers.items()} == dict.fromkeys(tiers, 1)


# Every property the theme sets is checked against the value Blender exports after the theme is loaded.
@pytest.mark.skipif(not BLENDERS, reason=SKIP_REASON)
@pytest.mark.parametrize("variable", BLENDERS)
def test_blender_loads_every_value_in_the_theme(variable: str, tmp_path: Path) -> None:
    built = build((ROOT / "inky.xml.template").read_text(encoding="utf-8"), load_tokens(ROOT / "tokens.toml"))
    theme = tmp_path / "inky.xml"
    theme.write_text(built.xml, encoding="utf-8")
    exported_folder = tmp_path / "exported"
    exported_folder.mkdir()

    expected = read_entries(theme)
    exported = read_entries(export(os.environ[variable], exported_folder, theme))
    differences = {
        path: (expected.get(path), value)
        for path, value in exported.items()
        if not is_struct(value) and as_loaded(expected.get(path), value) != value
    }

    assert differences == {}
