"""Resumable original Film01 cine chunk safety, model-only tests."""
import json
from pathlib import Path
from unittest.mock import patch
import pytest
from fastapi import HTTPException
from . import stickman_film01_cinematic as cine

class Reply:
    def __init__(self, doc):
        self.raw=json.dumps(doc).encode("utf-8")
    def __enter__(self): return self
    def __exit__(self,*unused): return False
    def read(self,n): return self.raw[:n]

def sidecar_preview():
    return {
        "filmId":"original.stickman.mirror-took-my-life.01",
        "totalFilmFrames":2880,"shotCount":18,
        "inFrameText":False,"productionReady":False,"fullFilmRendered":False,
        "previews":[
            {"frame":i,"width":270,"height":480,"mimeType":"image/png",
             "base64Data":"AAAA"}
            for i in [36,410,817,1620,2125,2440]
        ]
    }

def test_p05_preview_fixed_to_original_script_and_bounded():
    with patch.object(cine,"urlopen",return_value=Reply(sidecar_preview())) as get:
        x=cine.storyboard_preview()
    req=get.call_args.args[0]
    assert req.get_method()=="GET"
    assert req.full_url.endswith("/api/v1/stickman/film01/cinematic-v1/storyboard-preview")
    assert x["fullFilmRendered"] is False

@pytest.mark.parametrize("mutation",[
    {"filmId":"some.untrusted.film"}, {"totalFilmFrames":96},
    {"productionReady":True}, {"inFrameText":True},
    {"previews":[]},
])
def test_wrong_foreign_or_text_storyboards_fail_closed(mutation):
    with patch.object(cine,"urlopen",return_value=Reply({**sidecar_preview(),**mutation})):
        with pytest.raises(HTTPException):
            cine.storyboard_preview()

def test_no_caller_path_and_fixed_chunk_path_inside_videos(tmp_path):
    assert cine.TOTAL_CHUNKS==60
    assert cine._chunk_file(0,tmp_path)==tmp_path/"videos"/cine.PART_ROOT/"part-000.mp4"
    assert cine._chunk_file(59,tmp_path)==tmp_path/"videos"/cine.PART_ROOT/"part-059.mp4"
    for num in [-1,60,4.2,True,"1"]:
        with pytest.raises(ValueError):
            cine._chunk_file(num,tmp_path)

def test_resume_status_starts_empty_then_safely_progresses(tmp_path):
    cp=cine.status(tmp_path)
    assert cp["segmentsCompleted"]==0
    assert cp["nextSegment"]==0
    assert cp["audioMastered"] is False
    assert cp["productionReady"] is False
    part=tmp_path/"videos"/cine.PART_ROOT
    part.mkdir(parents=True)
    (part/"part-000.mp4").write_bytes(b"placeholder")
    cp=cine.status(tmp_path)
    assert cp["segmentsCompleted"]==1 and cp["nextSegment"]==1
    (part/"part-002.mp4").write_bytes(b"placeholder")
    with pytest.raises(RuntimeError,match="not prefix"):
        cine.status(tmp_path)

def test_cannot_assemble_film_until_all_checkpoints_present(tmp_path):
    with pytest.raises(HTTPException) as info:
        cine.assemble_internal_silent(tmp_path)
    assert info.value.status_code==409
