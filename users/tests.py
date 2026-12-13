from django.contrib.auth.hashers import make_password
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .auth import SESSION_KEY
from .models import Farmer

GOOD_PASSWORD = "green-balcony-2026"


class AuthTests(TestCase):
    def setUp(self):
        cache.clear()
        self.farmer = Farmer.objects.create(name="Test Gardener", phone="01711111111",
                                            password=make_password(GOOD_PASSWORD))

    def login(self, phone="01711111111", password=GOOD_PASSWORD, **extra):
        return self.client.post(reverse("login"), {"phone": phone, "password": password, **extra})

    # sign-up
    def test_signup_creates_account_and_logs_in(self):
        r = self.client.post(reverse("signup"), {"name": "  New   Grower ", "phone": "01822222222",
                                                 "password": GOOD_PASSWORD, "confirm_password": GOOD_PASSWORD})
        self.assertRedirects(r, reverse("dashboard_after_login"))
        farmer = Farmer.objects.get(phone="01822222222")
        self.assertEqual(farmer.name, "New Grower")
        self.assertNotEqual(farmer.password, GOOD_PASSWORD)           # stored as a hash
        self.assertEqual(self.client.session[SESSION_KEY], farmer.pk)

    def test_signup_rejects_weak_password_bad_phone_and_duplicates(self):
        for data in (
            {"name": "A B", "phone": "01822222222", "password": "12345678", "confirm_password": "12345678"},
            {"name": "A B", "phone": "12345", "password": GOOD_PASSWORD, "confirm_password": GOOD_PASSWORD},
            {"name": "A B", "phone": "01711111111", "password": GOOD_PASSWORD, "confirm_password": GOOD_PASSWORD},
            {"name": "A B", "phone": "01822222222", "password": GOOD_PASSWORD, "confirm_password": "different-pass-1"},
        ):
            r = self.client.post(reverse("signup"), data)
            self.assertEqual(r.status_code, 200, data)
            self.assertFalse(Farmer.objects.filter(phone="01822222222").exists())
        self.assertEqual(Farmer.objects.count(), 1)

    # log-in and log-out
    def test_members_page_needs_login(self):
        r = self.client.get(reverse("dashboard_after_login"))
        self.assertRedirects(r, reverse("login") + "?next=%2Fdashboard_after_login%2F")
        r = self.client.get(reverse("edit_details"))
        self.assertEqual(r.status_code, 302)

    def test_login_starts_session_and_follows_safe_next(self):
        r = self.login(next="/edit_details/")
        self.assertRedirects(r, "/edit_details/")
        self.assertEqual(self.client.get(reverse("dashboard_after_login")).status_code, 200)

    def test_login_ignores_next_to_other_sites(self):
        r = self.login(next="https://evil.example.com/")
        self.assertRedirects(r, reverse("dashboard_after_login"))

    def test_wrong_password_gives_same_error_as_unknown_phone(self):
        wrong = self.login(password="wrong-password")
        unknown = self.login(phone="01999999999")
        self.assertEqual(wrong.status_code, 401)
        self.assertEqual(unknown.status_code, 401)
        self.assertNotIn(SESSION_KEY, self.client.session)
        self.assertEqual(wrong.context["error"], unknown.context["error"])

    def test_login_locks_after_five_failures(self):
        for _ in range(5):
            self.login(password="wrong-password")
        r = self.login()                                   # right password, but locked
        self.assertEqual(r.status_code, 429)
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_logout_needs_post_and_ends_session(self):
        self.login()
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        r = self.client.post(reverse("logout"))
        self.assertRedirects(r, reverse("login"))
        self.assertEqual(self.client.get(reverse("dashboard_after_login")).status_code, 302)

    def test_session_id_changes_at_login(self):
        session = self.client.session
        session["visited"] = True
        session.save()
        before = session.session_key
        self.login()
        self.assertNotEqual(before, self.client.session.session_key)

    # edit details
    def test_edit_details_needs_current_password(self):
        self.login()
        r = self.client.post(reverse("edit_details"), {"name": "Changed", "phone": "01711111111",
                                                       "current_password": "wrong"})
        self.assertEqual(r.status_code, 200)
        self.farmer.refresh_from_db()
        self.assertEqual(self.farmer.name, "Test Gardener")

    def test_edit_details_saves_name_phone_and_password(self):
        self.login()
        r = self.client.post(reverse("edit_details"), {
            "name": "Changed Name", "phone": "01933333333", "current_password": GOOD_PASSWORD,
            "new_password": "rooftop-tomatoes-9", "confirm_password": "rooftop-tomatoes-9"})
        self.assertRedirects(r, reverse("dashboard_after_login"))
        self.farmer.refresh_from_db()
        self.assertEqual((self.farmer.name, self.farmer.phone), ("Changed Name", "01933333333"))
        self.client.post(reverse("logout"))
        self.assertEqual(self.login(phone="01933333333", password="rooftop-tomatoes-9").status_code, 302)
