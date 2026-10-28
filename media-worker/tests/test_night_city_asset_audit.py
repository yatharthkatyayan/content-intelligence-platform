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
