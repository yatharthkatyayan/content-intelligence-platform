"""Asset library: source image conservation, correct naming/index, safe idempotence."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw
from app import asset_library as a


class AssetLibraryTests(unittest.TestCase):
    def _sample(self, root):
        images=root/"images"
        images.mkdir(parents=True,exist_ok=True)
        entries=[]
        for i,(name,rel,desc) in enumerate((
            ("ChatGPT demo first.png","scene-layers/test/01-curtain.png","Original curtain foliage"),
            ("ChatGPT demo second.png","scene-layers/test/02-arch.png","Stone Gothic arch"),
            ("ChatGPT demo third.png","typography/number-words/chrome/one.png","Chrome ONE title"),
        )):
            img=Image.new("RGBA",(941,1672),(0,0,0,0))
            ImageDraw.Draw(img).rectangle((50+i*5,500,900,1100),
                                         fill=(i*50,200,150,255))
            if i==1:
                ImageDraw.Draw(img).ellipse((300,600,600,930),fill=(0,0,0,0))
            file=images/name
            img.save(file)
            digest=hashlib.sha256(file.read_bytes()).hexdigest()
            entries.append(a.ImageAsset(
                f"asset-{i+1}",name,rel,digest,desc,
                (("gothic","prop") if i<2 else ("chrome","one")),
                "sample",i+1,"test"))
        return entries

    def test_actual_fourteen_registry_entries_have_real_full_hashes(self):
        a.validate_registry()
        self.assertEqual(len(a.ASSETS),14)
        self.assertEqual(len({v.sha256 for v in a.ASSETS}),14)
        self.assertTrue(all(len(v.sha256)==64 for v in a.ASSETS))
        self.assertTrue(all(isinstance(v.tags,tuple) for v in a.ASSETS))
        self.assertEqual(len([v for v in a.ASSETS if v.group=="gothic-cathedral"]),7)
        self.assertEqual(len([v for v in a.ASSETS if v.group=="chrome-number-words"]),7)

    def test_organize_copies_byte_identical_images_into_meaningful_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            entries=self._sample(root)
            with patch.object(a,"ASSETS",tuple(entries)), \
                 patch.object(a,"LEGACY_BY_NAME",{x.legacy_filename:x for x in entries}), \
                 patch.object(a,"validate_registry",return_value=None):
                result=a.organize_image_library(root)
                self.assertEqual(result["status"],"ORGANIZED")
                self.assertEqual(len(result["installed"]),3)
                self.assertEqual(result["assetCount"],3)
                self.assertTrue(result["legacyRootCompatibilityPreserved"])
                self.assertEqual(result["unclassifiedRootImages"],[])
                for x in entries:
                    original=root/"images"/x.legacy_filename
                    canonical=root/"images"/x.relative_path
                    self.assertTrue(original.is_file())
                    self.assertTrue(canonical.is_file())
                    self.assertEqual(original.read_bytes(),canonical.read_bytes())
                    self.assertEqual(a.resolve_library_asset(root,x.legacy_filename,x.sha256),
                                     canonical)
                second=a.organize_image_library(root)
                self.assertEqual(second["installed"],[])
                self.assertEqual(len(second["verifiedExisting"]),3)
                self.assertEqual(a.read_image_library(root,"gothic")["count"],2)
                self.assertEqual(a.read_image_library(root,"chrome")["count"],1)
                manifest=json.loads((root/"images"/a.CATALOG_RELATIVE_PATH).read_text())
                self.assertEqual(manifest["assetCount"],3)

    def test_no_partial_copy_for_wrong_sha_and_unknown_images_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            entries=self._sample(root)
            (root/"images"/"new-falling-leaves.png").write_bytes(b"not-actually-valid")
            bad=a.ImageAsset("bad-sha",entries[1].legacy_filename,
                             entries[1].relative_path,"0"*64,
                             "Invalid","", "sample")
            with patch.object(a,"ASSETS",(entries[0],bad)),\
                 patch.object(a,"LEGACY_BY_NAME",{
                    x.legacy_filename:x for x in (entries[0],bad)}), \
                 patch.object(a,"validate_registry",return_value=None):
                with self.assertRaisesRegex(ValueError,"hash mismatch"):
                    a.organize_image_library(root)
                self.assertFalse((root/"images"/entries[0].relative_path).exists())
            with patch.object(a,"ASSETS",tuple(entries)), \
                 patch.object(a,"LEGACY_BY_NAME",{x.legacy_filename:x for x in entries}), \
                 patch.object(a,"validate_registry",return_value=None):
                result=a.organize_image_library(root)
                self.assertEqual(result["unclassifiedRootImages"],["new-falling-leaves.png"])

    def test_existing_different_canonical_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            entry=self._sample(root)[0]
            canonical=root/"images"/entry.relative_path
            canonical.parent.mkdir(parents=True,exist_ok=True)
            canonical.write_bytes(b"unrelated")
            with patch.object(a,"ASSETS",(entry,)), \
                 patch.object(a,"LEGACY_BY_NAME",{entry.legacy_filename:entry}), \
                 patch.object(a,"validate_registry",return_value=None):
                with self.assertRaises(ValueError):
                    a.organize_image_library(root)
                self.assertEqual(canonical.read_bytes(),b"unrelated")

    def test_catalog_pre_migration_is_honest_and_guards_bad_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.assertEqual(a.read_image_library(root)["status"],"UNINITIALIZED")
            entries=self._sample(root)
            with patch.object(a,"ASSETS",tuple(entries)), \
                 patch.object(a,"LEGACY_BY_NAME",{x.legacy_filename:x for x in entries}), \
                 patch.object(a,"validate_registry",return_value=None):
                a.organize_image_library(root)
                with self.assertRaises(ValueError):
                    a.read_image_library(root,"../escape")
