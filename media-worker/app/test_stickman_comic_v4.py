"""Animation QA of the new WHITEBOARD (not dark-infographic) stickman style."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

from . import stickman_comic_v4 as comic


class ExpressiveWhiteboardComicTest(unittest.TestCase):

    def test_exact_narration_partitions_into_timed_captions(self):
        self.assertEqual(9,len(comic.BEATS))
        for title,script,mode in comic.BEATS:
            self.assertTrue(title and mode)
            self.assertEqual(" ".join(comic._caption_words(script)),script)
            self.assertGreaterEqual(len(comic._caption_words(script)),2)

    def test_all_nine_scenes_are_portrait_whiteboard_not_dark_presentation(self):
        for index in range(9):
            frame=comic.compose(index,1.0,3.2,2.7)
            self.assertEqual((540,960),frame.size)
            self.assertEqual("RGB",frame.mode)
            self.assertEqual(comic.PAPER,frame.getpixel((510,101)))
            # Header text paints non-white pixels but one exact glyph pixel
            # would be font-rasterization dependent on the worker image.
            title=frame.crop((30,38,220,78))
            self.assertTrue(any(pixel != comic.PAPER for pixel in title.getdata()))

    def test_true_joints_change_even_when_world_camera_is_fixed(self):
        im=Image.new("RGB",(540,960),comic.PAPER)
        draw=ImageDraw.Draw(im)
        f1=comic.rig(draw,200,700,.10,1.0,"sprint")
        f2=comic.rig(draw,200,700,.38,1.0,"sprint")
        self.assertNotEqual(f1["leftHand"],f2["leftHand"])
        self.assertNotEqual(f1["leftFoot"],f2["leftFoot"])
        self.assertNotEqual(f1["rightFoot"],f2["rightFoot"])

    def test_climb_is_not_a_static_slide_or_only_camera_movement(self):
        im=Image.new("RGB",(540,960),comic.PAPER)
        d=ImageDraw.Draw(im)
        a=comic.rig(d,405,700,.3,.9,"climb")
        b=comic.rig(d,405,700,.9,.9,"climb")
        self.assertNotEqual(a["leftHand"],b["leftHand"])
        self.assertNotEqual(a["leftFoot"],b["leftFoot"])
        self.assertNotEqual(
            comic.compose(6,.6,3.7,3.3).tobytes(),
            comic.compose(6,2.9,3.7,3.3).tobytes(),
        )

    def test_actual_time_interpolation_changes_chase_and_throw_props(self):
        self.assertNotEqual(
            comic.compose(2,.3,3.0,2.7).tobytes(),
            comic.compose(2,1.3,3.0,2.7).tobytes(),
        )
        self.assertNotEqual(
            comic.compose(5,.2,3.0,2.7).tobytes(),
            comic.compose(5,2.3,3.0,2.7).tobytes(),
        )

    def test_real_kokoro_audio_is_required_not_engine_fallback(self):
        class FakeKokoro:
            def __init__(self):
                self.lang_code=""
                self.voice=""
                self.speed=0.
            def synthesize(self,phrase,file,voice=None):
                self.assert_never_called = None
                sf.write(file,np.ones(2*24000+12000,dtype=np.float32)*.04,24000)
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(comic,"KokoroTtsEngine",FakeKokoro):
                speech,timings,spokentimes,rate=comic._voice(Path(folder))
            self.assertEqual(24000,rate)
            self.assertEqual(9,len(timings))
            self.assertEqual(9,len(spokentimes))
            self.assertAlmostEqual(sum(timings),len(speech)/rate,places=2)
            self.assertGreater(len(speech)/rate,20)

        class BrokenKokoro:
            def __init__(self):
                self.lang_code=""
                self.voice=""
                self.speed=1.
            def synthesize(self,*args,**kwargs):
                raise RuntimeError("Kokoro synth failed")
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(comic,"KokoroTtsEngine",BrokenKokoro):
                with self.assertRaisesRegex(RuntimeError,"Kokoro synth failed"):
                    comic._voice(Path(folder))

    def test_exaggerated_comic_faces_have_real_size_and_acting_variation(self):
        # The schematic tiny-head V3 was rejected despite animation tests.
        x,y=212,710
        scared=Image.new("RGB",(540,960),comic.PAPER)
        thinking=Image.new("RGB",(540,960),comic.PAPER)
        p=comic.rig(ImageDraw.Draw(scared),x,y,.27,1.24,
                    "panic","scared")
        q=comic.rig(ImageDraw.Draw(thinking),x,y,.27,1.24,
                    "idle","thinking")
        self.assertEqual(p["head"],q["head"])
        face_box=(30,270,380,555)
        a=scared.crop(face_box)
        b=thinking.crop(face_box)
        self.assertNotEqual(a.tobytes(),b.tobytes())
        pixels=sum(1 for col in a.getdata() if all(v<75 for v in col))
        self.assertGreater(pixels,3000)

    def test_zombies_have_different_artwork_from_normal_people(self):
        person=Image.new("RGB",(540,960),comic.PAPER)
        undead=Image.new("RGB",(540,960),comic.PAPER)
        comic.rig(ImageDraw.Draw(person),250,719,.36,1.0,"panic",
                  "scared",zombie=False)
        comic.rig(ImageDraw.Draw(undead),250,719,.36,1.0,"shamble",
                  "scared",zombie=True)
        self.assertNotEqual(person.tobytes(),undead.tobytes())

    def test_existing_final_is_read_only_not_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/comic.FILENAME
            f.write_bytes(b"IMMUTABLE")
            with patch.object(comic,"inspect",return_value={"sha256":"abc"}):
                with patch.object(comic,"_voice",side_effect=AssertionError("re-rendered")):
                    result=comic.render(Path(folder))
            self.assertEqual("ALREADY_PRESENT",result["status"])
            self.assertEqual(b"IMMUTABLE",f.read_bytes())


if __name__=="__main__":
    unittest.main()
