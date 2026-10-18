"""Regression gates for cinematic stickman zombie experiment."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

from . import stickman_zombie as zombie


class ZombiePreviewTest(unittest.TestCase):
    def test_9_beats_caption_matches_entire_original_narration(self):
        self.assertEqual(9, len(zombie.BEATS))
        self.assertEqual((540,960,24),(zombie.W,zombie.H,zombie.FPS))
        self.assertTrue(all(text and title and mode for title,text,mode in zombie.BEATS))
        for i,(_,spoken,_) in enumerate(zombie.BEATS):
            self.assertEqual(zombie.BEATS[i][1],spoken)

    def test_actual_scene_frames_are_2d_portrait_with_action(self):
        with patch.object(zombie,"backdrop",wraps=zombie.backdrop):
            for i in range(9):
                picture=zombie.scene_frame(i,1,4)
                self.assertEqual((540,960),picture.size)
                self.assertEqual("RGB",picture.mode)
        frame_a=zombie.scene_frame(2,.1,4)
        frame_b=zombie.scene_frame(2,2.7,4)
        self.assertNotEqual(frame_a.tobytes(),frame_b.tobytes())
        self.assertNotEqual(
            zombie.scene_frame(5,.25,4).tobytes(),
            zombie.scene_frame(5,3.2,4).tobytes(),
        )

    def test_kokoro_measurements_drive_each_scene_time(self):
        class FakeKokoro:
            def __init__(self):
                self.voice=""
                self.speed=0
                self.lang_code=""
            def synthesize(self,text,output_path,voice=None):
                sf.write(output_path,np.ones(24000*3,dtype=np.float32)*.02,24000)

        with tempfile.TemporaryDirectory() as temp:
            with patch.object(zombie,"KokoroTtsEngine",FakeKokoro):
                audio,durations,rate=zombie._narration(Path(temp))
            self.assertEqual(9,len(durations))
            self.assertEqual(24000,rate)
            self.assertAlmostEqual(sum(durations),len(audio)/24000,places=2)
            self.assertGreater(len(audio)/24000,20)

    def test_kokoro_errors_must_not_fall_back_to_espeak(self):
        class BrokenKokoro:
            def __init__(self):
                self.voice=""
                self.lang_code=""
                self.speed=1
            def synthesize(self,text,output_path,voice=None):
                raise RuntimeError("Kokoro unavailable")

        with tempfile.TemporaryDirectory() as temp:
            with patch.object(zombie,"KokoroTtsEngine",BrokenKokoro):
                with self.assertRaisesRegex(RuntimeError,"Kokoro unavailable"):
                    zombie._narration(Path(temp))

    def test_existing_output_is_only_inspected_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            file=Path(temp)/zombie.OUTPUT_NAME
            file.write_bytes(b"immutable-existing-file")
            result={
                "durationSeconds":36.1,"sizeBytes":len(file.read_bytes()),
                "sha256":"a"*64,"width":1080,"height":1920,"fps":24,
                "audioPresent":True,"ttsEngine":"kokoro",
                "voice":"am_michael","sceneCount":9,
            }
            with patch.object(zombie,"inspect",return_value=result):
                with patch.object(zombie,"_narration",side_effect=AssertionError("new render")):
                    outcome=zombie.render(Path(temp))
            self.assertEqual("ALREADY_PRESENT",outcome["status"])
            self.assertEqual(b"immutable-existing-file",file.read_bytes())



    def test_v2_audio_only_master_is_hash_pinned_and_preserves_v1(self):
        from app import main
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp)
            source=base/zombie.OUTPUT_NAME
            source.write_bytes(b"original-unaltered-v1")
            def inspect(file):
                return {
                    "sha256":zombie.V1_VERIFIED_SHA256 if file.name==zombie.OUTPUT_NAME else "b"*64,
                    "durationSeconds":31.24,"width":1080,"height":1920,
                    "fps":24,"audioPresent":True,
                    "sizeBytes":file.stat().st_size,"ttsEngine":"kokoro",
                }
            def mastered(src,dst):
                self.assertEqual(b"original-unaltered-v1",src.read_bytes())
                dst.write_bytes(b"new-mastered-v2")
                return ({"input_i":-27.91},{"input_i":-16.81,"input_tp":-4.89})
            with patch.object(zombie,"inspect",side_effect=inspect), \
                    patch.object(main,"remaster_video_audio_two_pass",side_effect=mastered):
                r=zombie.master_audio(base)
            self.assertEqual("MASTERED",r["status"])
            self.assertEqual(b"original-unaltered-v1",source.read_bytes())
            self.assertEqual(b"new-mastered-v2",(base/zombie.MASTER_NAME).read_bytes())

    def test_v2_refuses_changed_source_digest(self):
        with tempfile.TemporaryDirectory() as temp:
            file=Path(temp)/zombie.OUTPUT_NAME
            file.write_bytes(b"untrusted")
            with patch.object(zombie,"inspect",return_value={
                "sha256":"not-approved","durationSeconds":31.24,
            }):
                with self.assertRaisesRegex(RuntimeError,"source hash mismatch"):
                    zombie.master_audio(Path(temp))

if __name__=="__main__":
    unittest.main()
