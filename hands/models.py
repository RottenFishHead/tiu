from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from poker.models import PokerSession
from .fields import CARD_CHOICES, POSITION_CHOICES, IMAGE_CHOICES, STACK_CHOICES, RESULTS_CHOICES, \
    ACTION_CHOICES, STREET_CHOICES



class Hands(models.Model):
    title = models.CharField(max_length=100, blank=True, null=True, editable=False)
    session = models.ForeignKey(PokerSession, on_delete=models.CASCADE, related_name='session')
    hero = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hero')
    result = models.CharField(max_length=4, choices=RESULTS_CHOICES)
    effective = models.CharField(max_length=30, choices=STACK_CHOICES)
    hero_card_1 = models.CharField(max_length=30, choices=CARD_CHOICES)
    hero_card_2 = models.CharField(max_length=30, choices=CARD_CHOICES)
    villian_card_1 = models.CharField(max_length=30, choices=CARD_CHOICES)
    villian_card_2 = models.CharField(max_length=30, choices=CARD_CHOICES)
    hero_position = models.CharField(max_length=30, choices=POSITION_CHOICES)
    villian_position = models.CharField(max_length=30, choices=POSITION_CHOICES)
    villian_image = models.CharField(max_length=50, choices=IMAGE_CHOICES)
    hero_stack = models.CharField(max_length=30, choices=STACK_CHOICES)
    villian_stack = models.CharField(max_length=30, choices=STACK_CHOICES)
    flop1 = models.CharField(max_length=30, choices=CARD_CHOICES,blank=True, null=True)
    flop2 = models.CharField(max_length=30, choices=CARD_CHOICES,blank=True, null=True)
    flop3 = models.CharField(max_length=30, choices=CARD_CHOICES,blank=True, null=True)
    turn = models.CharField(max_length=30, choices=CARD_CHOICES, blank=True, null=True)
    river = models.CharField(max_length=30, choices=CARD_CHOICES, blank=True, null=True)
    preflop_callers = models.DecimalField(decimal_places=0, max_digits=1, blank=True, null=True)
    flop_callers = models.DecimalField(decimal_places=0, max_digits=1, blank=True, null=True)
    turn_callers = models.DecimalField(decimal_places=0, max_digits=1, blank=True, null=True)
    river_callers = models.DecimalField(decimal_places=0, max_digits=1, blank=True, null=True)
    notes = models.TextField(max_length=5000, blank=True, null=True)
    created = models.DateField(auto_now_add=True)
    
    def __str__(self):
        return self.title or f"Hand #{self.pk}"

    def build_title(self):
        labels = dict(CARD_CHOICES)
        card_1 = labels.get(self.hero_card_1, self.hero_card_1)
        card_2 = labels.get(self.hero_card_2, self.hero_card_2)
        return f"Hand #{self.pk} - {card_1} {card_2}"

    def save(self, *args, **kwargs):
        # The ID only exists after the first insert, so set the title afterwards.
        super().save(*args, **kwargs)
        title = self.build_title()
        if self.title != title:
            self.title = title
            type(self).objects.filter(pk=self.pk).update(title=title)
    
    def get_absolute_url(self):
        return reverse("hands:hand_detail", kwargs={"hand_id": self.pk})


class HandAction(models.Model):
    ACTOR_CHOICES = (
        ('hero', 'Hero'),
        ('villain', 'Villain'),
    )

    hand = models.ForeignKey(Hands, on_delete=models.CASCADE, related_name='actions')
    street = models.CharField(max_length=10, choices=STREET_CHOICES)
    sequence = models.PositiveIntegerField()
    actor = models.CharField(max_length=10, choices=ACTOR_CHOICES)
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    amount = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)

    class Meta:
        ordering = ('sequence', 'pk')
        constraints = [
            models.UniqueConstraint(
                fields=('hand', 'sequence'),
                name='unique_hand_action_sequence',
            ),
        ]
