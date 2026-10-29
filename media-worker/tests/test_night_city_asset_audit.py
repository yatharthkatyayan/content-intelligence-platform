"""Tests for read-only Night City inspection (synthetic QA fixtures only)."""
import base64
from io import BytesIO
from pathlib import Path

from PIL import Image

from app.night_city_asset_audit import inspect_page


def test_missing_folder_is_reported(tmp_path: Path):
    result = inspect_page(tmp_path, 0)
    assert result["status"] == "NIGHT_CITY_FOLDER_NOT_FOUND"


def test_real_alpha_metadata_and_preview_no_source_changes(tmp_path: Path):
    folder = tmp_path / "images" / "night city"
    folder.mkdir(parents=True)
    file = folder / "not-named-like-asset.png"
    image = Image.new("RGBA", (120, 80), (0, 0, 0, 0))
    for x in range(25, 85):
        for y in range(18, 64):
            image.putpixel((x, y), (250, 60, 140, 255))
    image.save(file)
    original_bytes = file.read_bytes()
    result = inspect_page(tmp_path, 0)
    assert result["status"] == "OK"
    assert result["totalFiles"] == 1
    assert result["pages"] == 1
    assert result["files"][0]["filename"] == "not-named-like-asset.png"
    assert result["files"][0]["fractionTransparent"] > 0.50
    assert result["files"][0]["alphaExtrema"] == [0, 255]
    assert result["previewMime"] == "image/jpeg"
    with Image.open(BytesIO(base64.b64decode(result["previewBase64"]))) as preview:
        assert preview.size == (648, 340)
    assert file.read_bytes() == original_bytes


def test_pagination_and_case_insensitive_folder(tmp_path: Path):
    folder = tmp_path / "images" / "Night-City"
    folder.mkdir(parents=True)
    for index in range(8):
        Image.new("RGB", (24, 30), (index, 10, 20)).save(folder / f"random-{index:02d}.png")
    first, second = inspect_page(tmp_path, 0), inspect_page(tmp_path, 1)
    assert first["totalFiles"] == 8
    assert first["pages"] == 2
    assert len(first["files"]) == 6
    assert len(second["files"]) == 2
    assert first["files"][0]["fractionOpaque"] == 1.0


def test_ancient_runes_pages_are_source_preserving_and_path_scoped(tmp_path: Path):
    from app.night_city_asset_audit import inspect_ancient_runes_page
    assert inspect_ancient_runes_page(tmp_path, 0)["status"] == "ANCIENT_RUNES_FOLDER_NOT_FOUND"
    folder = tmp_path / "images" / "Ancient_Rune"
    folder.mkdir(parents=True)
    source = folder / "ruin-cutout.png"
    Image.new("RGBA", (80, 60), (0, 0, 0, 0)).save(source)
    before = source.read_bytes()
    result = inspect_ancient_runes_page(tmp_path, 0)
    assert result["status"] == "OK"
    assert result["totalFiles"] == 1
    assert result["files"][0]["fractionTransparent"] == 1
    assert result["files"][0]["filename"] == "ruin-cutout.png"
    assert source.read_bytes() == before
    for bad in (-1, 20, "0"):
        import pytest
        with pytest.raises(ValueError):
            inspect_ancient_runes_page(tmp_path, bad)



def test_ancient_rune_folder_and_alpha(tmp_path: Path):
    from app.night_city_asset_audit import inspect_ancient_runes_page
    assert inspect_ancient_runes_page(tmp_path, 0)["status"] == "ANCIENT_RUNES_FOLDER_NOT_FOUND"
    folder = tmp_path / "images" / "Ancient_Rune"
    folder.mkdir(parents=True)
    source = folder / "rune.png"
    Image.new("RGBA", (80, 60), (0, 0, 0, 0)).save(source)
    before = source.read_bytes()
    result = inspect_ancient_runes_page(tmp_path, 0)
    assert result["status"] == "OK"
    assert result["totalFiles"] == 1
    assert result["files"][0]["fractionTransparent"] == 1.0
    assert source.read_bytes() == before



def test_generic_world_asset_audit_same_art_invariant(tmp_path: Path):
    from app.night_city_asset_audit import inspect_world_page
    folder = tmp_path / "images" / "shadow realm"
    folder.mkdir(parents=True)
    original = folder / "Unknown Frame (1).png"
    source = Image.new("RGBA", (167,94), (0,0,0,0))
    source.paste((34,35,99,255), (13,14,112,82))
    source.save(original)
    before = original.read_bytes()
    result = inspect_world_page(tmp_path,"shadow-realm",0)
    assert result["status"] == "OK"
    assert result["totalFiles"] == 1
    assert result["root"] == "generated/images/shadow realm"
    assert result["files"][0]["filename"] == original.name
    assert 0 < result["files"][0]["fractionTransparent"] < 1
    assert result["files"][0]["sha256"] == __import__("hashlib").sha256(before).hexdigest()
    assert original.read_bytes() == before


def test_generic_world_folder_alias_and_missing(tmp_path: Path):
    from app.night_city_asset_audit import inspect_world_page
    assert inspect_world_page(tmp_path,"shadow-realm",0)["status"] == "WORLD_IMAGE_FOLDER_NOT_FOUND"
    folder = tmp_path / "images" / "Shadow_Realm"
    folder.mkdir(parents=True)
    Image.new("RGB",(30,30),(12,13,14)).save(folder/"moon.png")
    assert inspect_world_page(tmp_path,"shadow-realm",0)["files"][0]["filename"] == "moon.png"


def test_generic_world_slug_and_page_reject_paths(tmp_path: Path):
    import pytest
    from app.night_city_asset_audit import inspect_world_page
    for world in ("../secrets", "/home/me", "shadow/realm", "shadow_realm", ".", "", "A", "a"*52):
        with pytest.raises(ValueError):
            inspect_world_page(tmp_path,world,0)
    for page in (-1,20,"0"):
        with pytest.raises(ValueError):
            inspect_world_page(tmp_path,"shadow-realm",page)
