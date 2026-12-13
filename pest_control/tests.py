from django.test import SimpleTestCase

URL = "/pest-control/chatbot/"


class PestGuideTests(SimpleTestCase):
    def test_chosen_symptoms_match(self):
        data = self.client.get(URL, {"symptom": "Yellow leaves,White powdery substance"}).json()
        names = [s["symptom"] for s in data["symptoms"]]
        self.assertEqual(names, ["Yellow leaves", "White powdery substance"])
        self.assertEqual(data["overall_severity"], 6.5)

    def test_typed_words_in_any_order(self):
        data = self.client.get(URL, {"symptom": "leaves yellow"}).json()
        self.assertIn("Yellow leaves", [s["symptom"] for s in data["symptoms"]])

    def test_empty_or_tiny_input_is_refused(self):
        for value in ("", ",", "   ", "a,b"):
            self.assertEqual(self.client.get(URL, {"symptom": value}).status_code, 400, value)

    def test_unknown_symptom(self):
        r = self.client.get(URL, {"symptom": "<script>alert(1)</script>"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("error", r.json())
