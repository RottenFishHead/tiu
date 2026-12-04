from django import forms
from django.contrib import admin
from django.contrib.auth import get_user_model


HIDDEN_USERNAME = "Uschi"


def selectable_users(queryset=None):
    if queryset is None:
        queryset = get_user_model()._default_manager.all()
    return queryset.exclude(username__iexact=HIDDEN_USERNAME)


def hide_user_from_choice_field(field):
    if not isinstance(field, forms.ModelChoiceField):
        return
    if field.queryset.model is not get_user_model():
        return

    choices = []
    if field.empty_label is not None:
        choices.append(("", field.empty_label))
    choices.extend(
        (field.prepare_value(user), field.label_from_instance(user))
        for user in selectable_users(field.queryset)
    )
    field.choices = choices


class HideUserChoicesFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            hide_user_from_choice_field(field)


class HideUserChoicesAdminMixin:
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        field = super().formfield_for_foreignkey(db_field, request, **kwargs)
        hide_user_from_choice_field(field)
        return field


class HideUserRelatedFieldListFilter(admin.RelatedFieldListFilter):
    def field_choices(self, field, request, model_admin):
        choices = super().field_choices(field, request, model_admin)
        if field.remote_field.model is not get_user_model():
            return choices

        hidden_ids = {
            str(pk)
            for pk in get_user_model()._default_manager.filter(
                username__iexact=HIDDEN_USERNAME
            ).values_list("pk", flat=True)
        }
        return [choice for choice in choices if str(choice[0]) not in hidden_ids]
