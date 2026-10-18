"""Hard constraints for the separate local original stickman still bridge."""
import json
import unittest
from io import BytesIO
from unittest.mock import patch

from fastapi import HTTPException

from . import stickman_static_proxy as proxy


class DummyResponse:
    def __init__(self, payload):
        self.payload=json.dumps(payload).encode('utf8')
    def __enter__(self):
        return self
    def __exit__(self,*args):
        return False
    def read(self,limit):
        return self.payload[:limit]


class StickmanStaticProxyTests(unittest.TestCase):
    def test_fixed_original_svg_still_render_uses_no_arbitrary_inputs(self):
        body={
            'status':'RENDERED',
            'filePath':'generated/images/stickman-run-reference-svg-benchmark-v1.png',
            'width':1080,'height':1920,'sizeBytes':48000,
            'sha256':'a'*64,'renderer':'resvg',
        }
        with patch.object(proxy,'urlopen',return_value=DummyResponse(body)) as client:
            result=proxy.call_stickman('render')
        self.assertEqual('RENDERED',result['status'])
        request=client.call_args.args[0]
        self.assertEqual('POST',request.get_method())
        self.assertEqual(b'{}',request.data)
        self.assertTrue(request.full_url.endswith('/api/v1/stickman/render-run-still'))

    def test_rejects_wrong_image_geometry_and_output_name(self):
        valid={'filePath':'generated/images/stickman-run-reference-svg-benchmark-v1.png',
               'width':1080,'height':1920,'sizeBytes':100,'sha256':'a'*64}
        for bad in ({'height':1080},{'filePath':'../../wrong.png'},{'sha256':'bad'}):
            payload={**valid,**bad}
            with patch.object(proxy,'urlopen',return_value=DummyResponse(payload)):
                with self.assertRaises(HTTPException):
                    proxy.call_stickman('inspect')

    def test_does_not_allow_arbitrary_proxied_endpoints(self):
        with self.assertRaises(ValueError):
            proxy.call_stickman('http://example.org')

    def test_preview_requires_bounded_data(self):
        with patch.object(proxy,'urlopen',return_value=DummyResponse(
            {'previewBase64':'x'*80000})):
            with self.assertRaises(HTTPException):
                proxy.call_stickman('preview')


if __name__ == '__main__':
    unittest.main()
