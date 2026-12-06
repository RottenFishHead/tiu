from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AppAccessTests(TestCase):
    def setUp(self):
        self.user_model = get_user_model()

    def test_anonymous_visitors_must_log_in(self):
        for path in ("/", "/blog/", "/accounts/password_reset/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertRedirects(
                    response,
                    f"{reverse('login')}?next={path}",
                    fetch_redirect_response=False,
                )

    def test_login_page_remains_public(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Home")
        self.assertContains(response, "Login")
        self.assertNotContains(response, "Hi,")
        self.assertNotContains(response, "Poker Home")

    def test_authenticated_login_page_shows_logout_without_poker_navigation(self):
        user = self.user_model.objects.create_user(username="regular-user", password="pass")
        self.client.force_login(user)

        response = self.client.get(reverse("login"))

        self.assertContains(response, "Home")
        self.assertContains(response, "Hi, regular-user")
        self.assertContains(response, "Logout")
        self.assertNotContains(response, "Poker Home")

    def test_non_admin_users_can_access_bill_pages_but_not_dashboard(self):
        user = self.user_model.objects.create_user(username="regular-user", password="pass")
        self.client.force_login(user)

        self.assertEqual(self.client.get(reverse("john:bill_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("john:dashboard")).status_code, 403)
        self.assertEqual(self.client.get("/blog/").status_code, 200)

    def test_staff_users_can_access_john_dashboard(self):
        admin = self.user_model.objects.create_user(
            username="john-admin",
            password="pass",
            is_staff=True,
        )
        self.client.force_login(admin)

        self.assertEqual(self.client.get(reverse("john:dashboard")).status_code, 200)

    def test_uschi_can_access_john_but_not_other_apps(self):
        uschi = self.user_model.objects.create_user(
            username="Uschi",
            password="pass",
            is_staff=True,
        )
        self.client.force_login(uschi)

        self.assertEqual(self.client.get(reverse("john:bill_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("john:dashboard")).status_code, 403)
        bill_page = self.client.get(reverse("john:bill_list"))
        self.assertNotContains(bill_page, reverse("john:account_withdrawal_list"))
        self.assertNotContains(bill_page, "Reports")
        for path in (
            "/admin/",
            "/blog/",
            "/django_plotly_dash/",
            "/expenses/",
            "/hands/sendmail/",
            "/income/",
            "/poker/",
            "/todo/",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 403)
        self.assertRedirects(
            self.client.get("/"),
            reverse("john:bill_list"),
            fetch_redirect_response=False,
        )
        self.assertRedirects(
            self.client.post(reverse("logout")),
            reverse("login"),
            fetch_redirect_response=False,
        )

    def test_uschi_login_redirects_to_john(self):
        self.user_model.objects.create_user(username="Uschi", password="secret")

        response = self.client.post(reverse("login"), {
            "username": "Uschi",
            "password": "secret",
        })

        self.assertRedirects(
            response,
            reverse("john:bill_list"),
            fetch_redirect_response=False,
        )
