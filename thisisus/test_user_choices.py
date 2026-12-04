from django.contrib import admin
from django.contrib.auth import get_user_model
from django.forms import ModelChoiceField
from django.test import TestCase
from django.urls import reverse

from blog.admin import PostAdmin
from blog.models import Post
from expenses.admin import ExpenseAdmin
from expenses.forms import ExpenseForm
from expenses.models import Expense
from hands.forms import HandsForm
from income.admin import IncomeAdmin
from income.forms import IncomeForm
from income.models import Income
from poker.admin import PokerNoteAdmin, PokerSessionAdmin
from poker.forms import PokerSessionForm
from poker.models import PokerNote, PokerSession


class UserChoiceVisibilityTests(TestCase):
    def setUp(self):
        self.user_model = get_user_model()
        self.uschi = self.user_model.objects.create_user(username="Uschi", password="pass")
        self.visible_user = self.user_model.objects.create_user(
            username="VisibleUser",
            password="pass",
        )

    def assert_user_choice_hides_uschi(self, field):
        self.assertNotIn(
            "Uschi",
            [str(label) for _value, label in field.choices],
        )
        self.assertIn(self.uschi, field.queryset)

    def test_poker_head_to_head_selector_hides_uschi(self):
        user = self.user_model.objects.create_user(username="viewer", password="pass")
        self.client.force_login(user)

        response = self.client.get(reverse("poker:head_to_head_selector"))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Uschi")
        self.assertContains(response, "VisibleUser")

    def test_user_model_forms_hide_uschi_from_choices(self):
        forms = [
            ExpenseForm(),
            IncomeForm(),
            PokerSessionForm(),
            HandsForm(),
        ]

        for form in forms:
            user_fields = [
                field
                for field in form.fields.values()
                if isinstance(field, ModelChoiceField)
                and field.queryset.model is self.user_model
            ]
            with self.subTest(form=form.__class__.__name__):
                self.assertTrue(user_fields)
                for field in user_fields:
                    self.assert_user_choice_hides_uschi(field)

    def test_admin_user_fields_hide_uschi_from_choices(self):
        admin_fields = [
            (PostAdmin, Post, "author"),
            (ExpenseAdmin, Expense, "user"),
            (IncomeAdmin, Income, "user"),
            (PokerSessionAdmin, PokerSession, "player"),
            (PokerNoteAdmin, PokerNote, "player"),
        ]

        for admin_class, model, field_name in admin_fields:
            model_admin = admin_class(model, admin.site)
            model_field = model._meta.get_field(field_name)
            field = model_admin.formfield_for_foreignkey(model_field, request=None)

            with self.subTest(model=model.__name__, field=field_name):
                self.assert_user_choice_hides_uschi(field)

    def test_admin_user_related_filters_hide_uschi(self):
        admin_user = self.user_model.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="pass",
        )
        self.client.force_login(admin_user)

        for route_name in (
            "admin:blog_post_changelist",
            "admin:income_income_changelist",
            "admin:poker_pokersession_changelist",
        ):
            response = self.client.get(reverse(route_name))
            with self.subTest(route=route_name):
                self.assertEqual(response.status_code, 200)
                self.assertNotContains(response, "Uschi")
