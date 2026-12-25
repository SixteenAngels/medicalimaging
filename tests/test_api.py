import io,os,unittest
from unittest.mock import patch
from PIL import Image
from fastapi.testclient import TestClient
from api.app import app

class APITests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(TestClient(app).get("/health").status_code,200)
    def test_inspection(self):
        b=io.BytesIO();Image.new("RGB",(16,16)).save(b,format="PNG")
        client=TestClient(app)
        with patch.dict(os.environ,{"MEDICAL_API_TOKEN":"x"*32}):
            self.assertEqual(client.post("/v1/images/inspect",content=b.getvalue(),headers={"Content-Type":"image/png"}).status_code,401)
            r=client.post("/v1/images/inspect",content=b.getvalue(),headers={"Content-Type":"image/png","Authorization":"Bearer "+"x"*32})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()["width"],16)
