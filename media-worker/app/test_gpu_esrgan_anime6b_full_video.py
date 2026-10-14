"""Static offline model/video execution interface checks; never uses GPU/Internet."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
import json
from types import SimpleNamespace

SCRIPT = Path(__file__).resolve().parents[1] / "gpu-esrgan-anime6b-full-video.py"
spec = importlib.util.spec_from_file_location("anime6b_full", SCRIPT)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class Anime6BVideoGuards(unittest.TestCase):
    def test_invalid_mode_and_runtime_are_rejected(self):
        args=m.cli(["input.mp4","out.mp4","--mode","full",
                    "--max-runtime-sec","1100"])
        self.assertEqual("full",args.mode)
        self.assertEqual(1100,args.max_runtime_sec)
        for val in ("0","1300"):
            with self.assertRaises(SystemExit):
                m.cli(["input.mp4","output.mp4","--max-runtime-sec",val])
        with self.assertRaises(SystemExit):
            m.cli(["same.mp4","same.mp4"])

    def test_video_fps_and_duration_strict(self):
        stream={"streams":[{"width":1080,"height":1080,
               "avg_frame_rate":"24000/1001","duration":"70.945875",
               "nb_frames":"1701"}]}
        with patch.object(m.subprocess,"run",
               return_value=SimpleNamespace(stdout=json.dumps(stream))):
            self.assertEqual(1701,m.metadata(Path("video.mp4"))["frames"])
        stream["streams"][0]["width"]=720
        with patch.object(m.subprocess,"run",
               return_value=SimpleNamespace(stdout=json.dumps(stream))):
            with self.assertRaises(ValueError):m.metadata(Path("video.mp4"))

    def test_model_and_renderer_defaults_are_bounded(self):
        self.assertEqual(1800,m.MAX_FRAMES)
        self.assertEqual(4,m.MODEL.count("6B")*4)
        self.assertEqual("24000/1001",m.FPS)

if __name__=="__main__":
    unittest.main()
