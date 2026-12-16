from django import forms
from django.forms import inlineformset_factory
from thisisus.user_choices import HideUserChoicesFormMixin
from .models import HandAction, Hands
from .fields import ACTION_CHOICES, CARD_CHOICES, POSITION_CHOICES, RESULTS_CHOICES, STREET_CHOICES


class HandsForm(HideUserChoicesFormMixin, forms.ModelForm):
    
    result = forms.ChoiceField(
        choices=RESULTS_CHOICES,
        label='Win/Loss?',
        widget=forms.Select(attrs={'size': 1,
                                   

                                   })                    
                                    )

    hero_card_1 = forms.ChoiceField(
        choices=CARD_CHOICES,
        label='1st Card',
        widget=forms.Select(attrs={'size': 1

                                   })                    
                                    )
    hero_card_2 = forms.ChoiceField(
        choices=CARD_CHOICES,
        label='2nd Card',
        widget=forms.Select(attrs={'size': 1

                                   })                    
                                    )
    hero_position = forms.ChoiceField(
        choices=POSITION_CHOICES,
        label='H Position',
        widget=forms.Select(attrs={'size': 1

                                   })                    
                                    )
    villian_position = forms.ChoiceField(
        choices=POSITION_CHOICES,
        label='V Position',
        widget=forms.Select(attrs={'size': 1

                                   })                    
                                    )
    villian_card_1 = forms.ChoiceField(
        choices=CARD_CHOICES,
        label='1st Card',
        widget=forms.Select(attrs={'size': 1

                                   })                    
                                    )
    villian_card_2 = forms.ChoiceField(
        choices=CARD_CHOICES,
        label='2nd Card',
        widget=forms.Select(attrs={'size': 1

                                   })                    
                                    )
    class Meta:
        model = Hands
        fields = '__all__'


class HandActionForm(forms.ModelForm):
    street = forms.ChoiceField(
        choices=(('', 'Choose a street'),) + STREET_CHOICES,
        required=False,
    )
    actor = forms.ChoiceField(
        choices=(('', 'Choose a player'),) + HandAction.ACTOR_CHOICES,
        required=False,
    )
    action = forms.ChoiceField(
        choices=(('', 'Choose an action'),) + ACTION_CHOICES,
        required=False,
    )
    amount = forms.DecimalField(
        max_digits=6,
        decimal_places=2,
        required=False,
    )

    class Meta:
        model = HandAction
        fields = ('street', 'actor', 'action', 'amount')

    def clean(self):
        cleaned_data = super().clean()
        has_action_data = any(
            cleaned_data.get(field)
            for field in ('street', 'actor', 'action')
        ) or cleaned_data.get('amount') is not None
        if has_action_data:
            for field in ('street', 'actor', 'action'):
                if not cleaned_data.get(field):
                    self.add_error(field, 'Choose a street, player, and action.')
        return cleaned_data


HandActionFormSet = inlineformset_factory(
    Hands,
    HandAction,
    form=HandActionForm,
    extra=1,
    can_delete=True,
)

