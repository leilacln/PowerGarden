"""Exercise the actual Python HTTP handler on an ephemeral local port."""
import json
import threading
import unittest
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer
from launch import Handler, check_server
from unittest.mock import patch


class ServerChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.url='http://127.0.0.1:'+str(cls.server.server_port)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def post(self,data):
        request=urllib.request.Request(self.url+'/solve',json.dumps(data).encode(),{'Content-Type':'application/json'})
        return json.load(urllib.request.urlopen(request))

    def test_page_is_served(self):
        with urllib.request.urlopen(self.url) as r:
            raw=r.read()
            self.assertIn(b'Steady Flow Lab',raw)
            self.assertIn('compressor',raw.decode('utf-8'))
            self.assertIn('charset=utf-8',r.headers['Content-Type'])

    def test_supplied_pixel_font_is_served(self):
        with urllib.request.urlopen(self.url+'/assets/fonts/VCR_OSD_MONO_1.001.ttf') as response:
            self.assertEqual(response.headers['Content-Type'],'font/ttf')
            self.assertEqual(response.read()[:4],b'\x00\x01\x00\x00')

    def test_visual_assets_and_no_arbitrary_paths(self):
        for path in ['pixel_landscape.svg','hero_plant.svg','flowers/sunflower.svg','flowers/clover.svg','flowers/snowdrop.svg','flowers/daisy.svg','flowers/poppy.svg','flowers/iris.svg']:
            with urllib.request.urlopen(self.url+'/assets/'+path) as response:
                self.assertEqual(response.headers['Content-Type'],'image/svg+xml')
                self.assertTrue(response.read().startswith(b'<svg'))
        with self.assertRaises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(self.url+'/assets/model.py')
        self.assertEqual(error.exception.code,404)

    def test_startup_check(self):
        check_server(self.url+'/')

    def test_missing_page_returns_error_response(self):
        with patch('launch.Path.read_bytes',side_effect=FileNotFoundError('index.html missing')):
            with self.assertRaises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(self.url)
            self.assertEqual(e.exception.code,500)
            self.assertIn(b'Extract the entire ZIP',e.exception.read())

    def test_default_and_changed_operating_point(self):
        base=self.post({})
        self.assertAlmostEqual(base['result']['net_kw'],176.38168546,places=6)
        self.assertEqual(len(base['missions']),6)
        for mission in base['missions'].values():
            self.assertEqual(len(mission['checks']),len(mission['observations']))
        self.assertNotEqual(self.post({'ratio':8})['result']['net_kw'],base['result']['net_kw'])

    def test_invalid_inputs_return_400(self):
        for data in [{'mass_flow':0},{'p4':1000},{'extra':1},[]]:
            with self.assertRaises(urllib.error.HTTPError) as e:
                self.post(data)
            self.assertEqual(e.exception.code,400)


if __name__=='__main__':
    unittest.main(verbosity=2)
