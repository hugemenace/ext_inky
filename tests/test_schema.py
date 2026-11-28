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

from pathlib import Path
from tooling.lib.versions import Version
from tooling.lib.blender_session import BLENDERS, SKIP_REASON
from theme_schema.schema import Pair, Change, Schema, SchemaError, export, compare, read_schema, group_by_struct


def write_schema(folder: Path, version: str, theme: str) -> Schema:
    path = folder / f"{version}.xml"
    path.write_text(f"<bpy>\n{theme}\n</bpy>\n", encoding="utf-8")

    return read_schema(path)


def space(struct: str) -> str:
    return f"<space><{struct}/></space>"


def test_a_theme_is_read_as_property_paths(tmp_path: Path) -> None:
    schema = write_schema(
        tmp_path,
        "4.5.0",
        """
        <Theme name="Default">
          <view_3d>
            <ThemeView3D wire="#000000">
              <space><ThemeSpaceGradient header="#303030ff"></ThemeSpaceGradient></space>
            </ThemeView3D>
          </view_3d>
          <bone_color_sets>
            <ThemeBoneColorSet normal="#9a0000"></ThemeBoneColorSet>
            <ThemeBoneColorSet normal="#f74018"></ThemeBoneColorSet>
          </bone_color_sets>
        </Theme>
        <ThemeStyle><panel_title><ThemeFontStyle points="12"></ThemeFontStyle></panel_title></ThemeStyle>
        """,
    )

    assert schema.version == Version(4, 5, 0)
    assert schema.entries == {
        "Theme": "<Theme>",
        "Theme.name": "Default",
        "Theme.view_3d": "<ThemeView3D>",
        "Theme.view_3d.wire": "#000000",
        "Theme.view_3d.space": "<ThemeSpaceGradient>",
        "Theme.view_3d.space.header": "#303030ff",
        "Theme.bone_color_sets[0]": "<ThemeBoneColorSet>",
        "Theme.bone_color_sets[0].normal": "#9a0000",
        "Theme.bone_color_sets[1]": "<ThemeBoneColorSet>",
        "Theme.bone_color_sets[1].normal": "#f74018",
        "ThemeStyle": "<ThemeStyle>",
        "ThemeStyle.panel_title": "<ThemeFontStyle>",
        "ThemeStyle.panel_title.points": "12",
    }


def test_a_file_not_named_after_a_version_is_an_error(tmp_path: Path) -> None:
    path = tmp_path / "Blender_Dark.xml"
    path.write_text("<bpy></bpy>", encoding="utf-8")

    with pytest.raises(SchemaError, match="cannot read Blender_Dark.xml"):
        read_schema(path)


def test_a_new_struct_is_reported_once(tmp_path: Path) -> None:
    older = write_schema(tmp_path, "4.5.0", '<Theme><view_3d><ThemeView3D wire="#000000"/></view_3d></Theme>')
    newer = write_schema(
        tmp_path,
        "5.0.0",
        """
        <Theme>
          <view_3d><ThemeView3D wire="#000000"/></view_3d>
          <regions><ThemeRegions><sidebars><ThemeRegionsSidebars back="#000000"/></sidebars></ThemeRegions></regions>
        </Theme>
        """,
    )

    changes = compare(older, newer)

    assert changes.added == ["Theme.regions"]
    assert changes.removed == []
    assert compare(newer, older).removed == ["Theme.regions"]


def test_a_rename_in_the_same_struct_with_the_same_default_is_matched(tmp_path: Path) -> None:
    older = write_schema(tmp_path, "4.5.0", '<Theme><view_3d><ThemeView3D edge_crease="#cc0099"/></view_3d></Theme>')
    newer = write_schema(tmp_path, "5.0.0", '<Theme><view_3d><ThemeView3D crease="#cc0099"/></view_3d></Theme>')

    changes = compare(older, newer)

    assert changes.renamed == [Pair("Theme.view_3d.edge_crease", "Theme.view_3d.crease")]
    assert changes.removed == []
    assert changes.added == []


def test_a_shared_default_is_only_matched_if_one_name_contains_the_other(tmp_path: Path) -> None:
    older = write_schema(
        tmp_path,
        "4.5.0",
        '<Theme><view_3d><ThemeView3D edge_seam="#db2512" act_spline="#db2512"/></view_3d></Theme>',
    )
    newer = write_schema(tmp_path, "5.0.0", '<Theme><view_3d><ThemeView3D seam="#db2512"/></view_3d></Theme>')

    changes = compare(older, newer)

    assert changes.renamed == [Pair("Theme.view_3d.edge_seam", "Theme.view_3d.seam")]
    assert changes.removed == ["Theme.view_3d.act_spline"]


def test_a_rename_that_two_properties_could_match_is_not_guessed(tmp_path: Path) -> None:
    older = write_schema(
        tmp_path,
        "4.5.0",
        '<Theme><view_3d><ThemeView3D edge_bevel="#00a5ff" vertex_bevel="#00a5ff"/></view_3d></Theme>',
    )
    newer = write_schema(tmp_path, "5.0.0", '<Theme><view_3d><ThemeView3D bevel="#00a5ff"/></view_3d></Theme>')

    changes = compare(older, newer)

    assert changes.renamed == []
    assert changes.added == ["Theme.view_3d.bevel"]


def test_a_property_moved_to_another_struct_is_matched_by_name(tmp_path: Path) -> None:
    older = write_schema(
        tmp_path,
        "4.5.0",
        """
        <Theme>
          <view_3d><ThemeView3D handle_free="#000000"/></view_3d>
          <graph_editor><ThemeGraphEditor handle_free="#111111"/></graph_editor>
        </Theme>
        """,
    )
    newer = write_schema(
        tmp_path,
        "5.0.0",
        """
        <Theme>
          <view_3d><ThemeView3D/></view_3d>
          <graph_editor><ThemeGraphEditor/></graph_editor>
          <common><ThemeCommon><curves><ThemeCommonCurves handle_free="#000000"/></curves></ThemeCommon></common>
        </Theme>
        """,
    )

    changes = compare(older, newer)

    assert changes.moved == [
        Pair("Theme.view_3d.handle_free", "Theme.common.curves.handle_free"),
        Pair("Theme.graph_editor.handle_free", "Theme.common.curves.handle_free"),
    ]
    assert changes.removed == []
    assert changes.added == ["Theme.common"]


def test_struct_types_and_defaults_are_compared_separately(tmp_path: Path) -> None:
    older = write_schema(
        tmp_path,
        "4.5.0",
        f'<Theme><view_3d><ThemeView3D wire="#000000">{space("ThemeSpaceGeneric")}</ThemeView3D></view_3d></Theme>',
    )
    newer = write_schema(
        tmp_path,
        "5.0.0",
        f'<Theme><view_3d><ThemeView3D wire="#111111">{space("ThemeSpaceGradient")}</ThemeView3D></view_3d></Theme>',
    )

    changes = compare(older, newer)

    assert changes.retyped == [Change("Theme.view_3d.space", "<ThemeSpaceGeneric>", "<ThemeSpaceGradient>")]
    assert changes.defaults == [Change("Theme.view_3d.wire", "#000000", "#111111")]


def test_paths_are_grouped_by_their_parent_struct_type(tmp_path: Path) -> None:
    schema = write_schema(
        tmp_path,
        "4.5.0",
        """
        <Theme>
          <view_3d><ThemeView3D><space><ThemeSpaceGradient title="#eeeeee"/></space></ThemeView3D></view_3d>
          <outliner><ThemeOutliner><space><ThemeSpaceGeneric title="#ffffff"/></space></ThemeOutliner></outliner>
          <console><ThemeConsole><space><ThemeSpaceGeneric title="#eeeeee"/></space></ThemeConsole></console>
        </Theme>
        """,
    )
    paths = ["Theme.view_3d.space.title", "Theme.outliner.space.title", "Theme.console.space.title"]

    assert group_by_struct(schema.entries, paths) == [
        ("ThemeSpaceGradient.title", ["Theme.view_3d.space.title"]),
        ("ThemeSpaceGeneric.title", ["Theme.outliner.space.title", "Theme.console.space.title"]),
    ]


@pytest.mark.skipif(not BLENDERS, reason=SKIP_REASON)
@pytest.mark.parametrize("variable", BLENDERS)
def test_blender_exports_its_default_theme(variable: str, tmp_path: Path) -> None:
    schema = read_schema(export(os.environ[variable], tmp_path))

    assert schema.entries["Theme"] == "<Theme>"
    assert schema.entries["ThemeStyle"] == "<ThemeStyle>"
    assert schema.entries["Theme.view_3d"] == "<ThemeView3D>"


def test_a_blender_that_cannot_run_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(SchemaError, match="cannot run"):
        export(str(tmp_path / "blender"), tmp_path)
