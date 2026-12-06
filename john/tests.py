from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import BillForm
from .models import Account, Bill


class ScheduledBillTests(TestCase):
    def setUp(self):
        self.account = Account.objects.create(name="Checking")
        self.admin = get_user_model().objects.create_user(
            username="john-admin",
            password="pass",
            is_staff=True,
        )
        self.client.force_login(self.admin)

    def test_bill_form_accepts_exact_due_date_without_monthly_day(self):
        form = BillForm(data={
            "name": "Annual insurance",
            "amount": "125.00",
            "due_day": "",
            "scheduled_date": "2026-02-20",
            "account": self.account.pk,
            "notes": "",
        })

        self.assertTrue(form.is_valid(), form.errors)
        bill = form.save()
        self.assertEqual(bill.scheduled_date, date(2026, 2, 20))
        self.assertIsNone(bill.due_day)

    @patch("john.views.timezone.localdate", return_value=date(2026, 1, 15))
    def test_bill_list_hides_scheduled_bill_until_its_due_month(self, _today):
        bill = Bill.objects.create(
            name="Annual insurance",
            amount="125.00",
            scheduled_date=date(2026, 2, 20),
            account=self.account,
        )

        response = self.client.get(reverse("john:bill_list"))
        self.assertNotIn(bill, response.context["bills"])

        with patch("john.views.timezone.localdate", return_value=date(2026, 2, 1)):
            response = self.client.get(reverse("john:bill_list"))
        bills = response.context["bills"]
        self.assertEqual([listed_bill.pk for listed_bill in bills], [bill.pk])
        self.assertEqual(bills[0].due_date, date(2026, 2, 20))

    def test_non_admin_can_access_bill_views_but_not_other_john_views(self):
        user = get_user_model().objects.create_user(username="bill-user", password="pass")
        bill = Bill.objects.create(
            name="Monthly insurance",
            amount="125.00",
            due_day=20,
            account=self.account,
        )
        self.client.force_login(user)

        for view_name, args in (
            ("bill_list", ()),
            ("paid_bills", ()),
            ("bill_create", ()),
            ("bill_detail", (bill.pk,)),
            ("bill_edit", (bill.pk,)),
            ("pay_bill", (bill.pk,)),
        ):
            with self.subTest(view=view_name):
                response = self.client.get(reverse(f"john:{view_name}", args=args))
                self.assertEqual(response.status_code, 200)

        for view_name in (
            "dashboard",
            "time_entries",
            "mileage_entries",
            "account_deposit_list",
            "account_withdrawal_list",
            "monthly_summary",
            "monthly_compensation_report",
            "export_all",
        ):
            with self.subTest(view=view_name):
                self.assertEqual(self.client.get(reverse(f"john:{view_name}")).status_code, 403)

    def test_only_john_admin_can_edit_payment_instructions(self):
        bill = Bill.objects.create(
            name="Monthly insurance",
            amount="125.00",
            due_day=20,
            account=self.account,
            payment_instructions="Pay through the provider portal.",
        )
        user = get_user_model().objects.create_user(username="bill-user", password="pass")
        self.client.force_login(user)

        edit_url = reverse("john:bill_edit", args=(bill.pk,))
        response = self.client.get(edit_url)
        self.assertContains(response, "Pay through the provider portal.")
        self.assertNotContains(response, 'name="payment_instructions"')

        update_data = {
            "name": bill.name,
            "amount": "125.00",
            "due_day": "20",
            "scheduled_date": "",
            "account": self.account.pk,
            "notes": "",
            "payment_instructions": "Changed by a non-admin.",
        }
        response = self.client.post(edit_url, update_data)
        self.assertRedirects(response, reverse("john:bill_list"), fetch_redirect_response=False)
        bill.refresh_from_db()
        self.assertEqual(bill.payment_instructions, "Pay through the provider portal.")

        create_data = {
            **update_data,
            "name": "New bill",
            "payment_instructions": "Added by a non-admin.",
        }
        response = self.client.post(reverse("john:bill_create"), create_data)
        self.assertRedirects(response, reverse("john:bill_list"), fetch_redirect_response=False)
        self.assertEqual(Bill.objects.get(name="New bill").payment_instructions, "")

        self.client.force_login(self.admin)
        response = self.client.get(edit_url)
        self.assertContains(response, 'name="payment_instructions"')

        update_data["payment_instructions"] = "Updated by the administrator."
        response = self.client.post(edit_url, update_data)
        self.assertRedirects(response, reverse("john:bill_list"), fetch_redirect_response=False)
        bill.refresh_from_db()
        self.assertEqual(bill.payment_instructions, "Updated by the administrator.")

    def test_non_admin_john_navbar_only_shows_bill_navigation(self):
        user = get_user_model().objects.create_user(username="bill-user", password="pass")
        self.client.force_login(user)

        response = self.client.get(reverse("john:bill_list"))

        for view_name in (
            "dashboard",
            "time_entries",
            "account_deposit_list",
            "monthly_summary",
            "monthly_compensation_report",
        ):
            href = f'href="{reverse(f"john:{view_name}")}"'
            with self.subTest(view=view_name):
                self.assertNotContains(response, href)
        self.assertContains(response, reverse("john:bill_list"))

    @patch("john.views.timezone.localdate", return_value=date(2026, 1, 15))
    def test_dashboard_shows_scheduled_bill_in_its_due_month(self, _today):
        bill = Bill.objects.create(
            name="Annual insurance",
            amount="125.00",
            scheduled_date=date(2026, 2, 20),
            account=self.account,
        )

        response = self.client.get(reverse("john:dashboard"))
        self.assertNotIn(bill.pk, [item.pk for item in response.context["due_soon_bills"]])

        with patch("john.views.timezone.localdate", return_value=date(2026, 2, 20)):
            response = self.client.get(reverse("john:dashboard"))
        self.assertIn(bill.pk, [item.pk for item in response.context["due_soon_bills"]])
