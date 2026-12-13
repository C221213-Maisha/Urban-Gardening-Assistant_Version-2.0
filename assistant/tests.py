from django.test import TestCase


class PageTests(TestCase):
    def test_public_pages_open(self):
        for path in ("/", "/about/", "/contact/", "/privacy/", "/crop_scheduler_chatbot/",
                     "/pest_control_chatbot/", "/companion_planting_chatbot/", "/companion_planting/",
                     "/users/login/", "/users/signup/"):
            self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_old_addresses(self):
        self.assertEqual(self.client.get("/index/").status_code, 404)
        self.assertRedirects(self.client.get("/login/"), "/users/login/", fetch_redirect_response=False)
        self.assertRedirects(self.client.get("/signup/"), "/users/signup/", fetch_redirect_response=False)

    def test_visitors_see_the_public_menu(self):
        r = self.client.get("/crop_scheduler_chatbot/")
        self.assertContains(r, "Sign up free")
        self.assertNotContains(r, "Log out")

    def test_companion_lookup(self):
        data = self.client.get("/companion_planting/get_companion_plants/", {"crop_name": "Tomato"}).json()
        self.assertEqual(data["companion_plants"], ["Basil", "Carrot", "Onion"])
        self.assertEqual(data["incompatible_plants"], ["Potato"])
