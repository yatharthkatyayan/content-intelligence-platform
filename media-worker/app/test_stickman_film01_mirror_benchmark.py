"""Film 01 mirror-acting fixed API mapping and original vector safety."""
import json
from unittest.mock import patch
import pytest
from fastapi import HTTPException

from . import stickman_film01_mirror_benchmark as film


class Reply:
    def __init__(self, doc):
        self.data = json.dumps(doc).encode()
    def __enter__(self): return self
    def __exit__(self, *unused): return False
    def read(self, maximum): return self.data[:maximum]


def expected():
    return {
        **film.EXPECTED,
        "status": "RENDERED", "frameCount": film.COUNT,
        "fps": film.RATE, "durationSeconds": film.DURATION,
        "width": 1080, "height": 1920,
        "renderer": "RESVG_ORIGINAL_ANIMATED_ACTING",
        "onScreenText": False, "productionReady": False, "fullFilmRendered": False,
        "svgSha256": "a"*64, "pngSha256": "b"*64,
    }


def test_fixed_original_render_never_passes_user_inputs():
    with patch.object(film, "urlopen", return_value=Reply(expected())) as open_mock:
        result=film._request("render")
    req=open_mock.call_args.args[0]
    assert req.get_method() == "POST"
    assert req.data == b"{}"
    assert req.full_url.endswith("/api/v1/stickman/film01/mirror-acting-v1/render-frames")
    assert result["frameCount"] == 192


@pytest.mark.parametrize("change", [
    {"frameDirectory": "generated/private"},
    {"renderer": "PIL_PAINT"},
    {"onScreenText": True},
    {"productionReady": True},
    {"fullFilmRendered": True},
    {"width": 720},
    {"durationSeconds": 120},
    {"svgSha256": "short"},
])
def test_bad_original_film_data_rejected(change):
    with patch.object(film, "urlopen", return_value=Reply({**expected(), **change})):
        with pytest.raises(HTTPException):
            film._request("render")


def test_preview_is_original_and_bounded():
    valid={
        "filmId": "original.stickman.mirror-took-my-life.01",
        "onScreenText": False, "productionReady": False,
        "previews": [
            {"frame":i,"width":270,"height":480,"mimeType":"image/png","previewBase64":"AAAA"}
            for i in [16,118]
        ]
    }
    with patch.object(film, "urlopen", return_value=Reply(valid)):
        assert film.preview()["filmId"] == "original.stickman.mirror-took-my-life.01"
    valid["previews"][0]["frame"]=99
    with patch.object(film, "urlopen", return_value=Reply(valid)):
        with pytest.raises(HTTPException):
            film.preview()
