import unittest
from unittest.mock import patch

from api.index import create_app


class AppTests(unittest.TestCase):
    def test_client_journey(self):
        client = create_app(lambda topic: f"# {topic}\n- A fact").test_client()
        home = client.get("/")
        self.assertIn(b"generate-button", home.data)
        home.close()
        script = client.get("/script.js")
        self.assertEqual(script.status_code, 200)
        script.close()
        self.assertEqual(client.post("/api/generate_questions", json={"inputText": "  Gravity "}).json,
                         {"questions": "# Gravity\n- A fact"})

    def test_bad_inputs(self):
        client = create_app(lambda _: self.fail("unexpected provider call")).test_client()
        for data in ([1], {}, {"inputText": []}, {"inputText": "  "}, {"inputText": "x"*16001}):
            self.assertEqual(client.post("/api/generate_questions", json=data).status_code, 400)

    @patch.dict("os.environ", {"GEMINI_API_KEY": "", "GEMINI_MODEL": ""})
    def test_missing_config(self):
        self.assertEqual(create_app().test_client().post("/api/generate_questions",
                         json={"inputText": "Plants"}).status_code, 503)

    def test_provider_failure_or_blank_not_success(self):
        def fail(_):
            raise RuntimeError("private diagnostics")
        for generator in (fail, lambda _: " "):
            r = create_app(generator).test_client().post("/api/generate_questions", json={"inputText": "Plants"})
            self.assertEqual(r.status_code, 502)
            self.assertNotIn("private diagnostics", r.get_data(as_text=True))
