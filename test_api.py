import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from api import server

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.http = server(port=0,db_path=str(Path(self.tmp.name)/"test.sqlite"))
        self.thread = threading.Thread(target=self.http.serve_forever,daemon=True)
        self.thread.start()
        self.url = "http://127.0.0.1:"+str(self.http.server_port)
    def tearDown(self):
        self.http.shutdown()
        self.thread.join()
        self.http.server_close()
        self.tmp.cleanup()
    def post(self, data):
        req = Request(self.url+"/intake",data=json.dumps(data).encode(),headers={"Content-Type":"application/json"})
        with urlopen(req,timeout=5) as response:
            return json.load(response)
    def test_persistent_replay(self):
        data = [{"id":"T1","email":"demo@example.com","category":"support"}]
        self.assertEqual(len(self.post(data)["accepted"]),1)
        self.assertEqual(self.post(data)["duplicate"],["T1"])
        data[0]["category"]="billing"
        self.assertEqual(self.post(data)["rejected"][0]["reason"],"id collision")
    def test_invalid_shape(self):
        with self.assertRaises(HTTPError) as err:
            self.post({"id":"bad"})
        self.assertEqual(err.exception.code,400)
    def test_health(self):
        with urlopen(self.url+"/health",timeout=5) as r:
            self.assertEqual(json.load(r),{"status":"ok"})
