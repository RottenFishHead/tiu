from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from poker.models import Casino, PokerSession
from .models import HandAction, Hands


class AddHandViewTests(TestCase):
    def test_add_hand_page_loads_for_session(self):
        user = get_user_model().objects.create_user(username="hand-test")
        casino = Casino.objects.create(name="Test Casino")
        session = PokerSession.objects.create(
            player=user,
            casino=casino,
            stakes="12",
            date="2026-01-01",
            buy_in=100,
        )
        self.client.force_login(user)

        response = self.client.get(reverse("hands:add_hand", args=[session.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="action-formset"')
        self.assertContains(response, "Add action")

    def test_add_hand_saves_multiple_ordered_actions_on_a_street(self):
        user = get_user_model().objects.create_user(username="multi-action-test")
        casino = Casino.objects.create(name="Test Casino")
        session = PokerSession.objects.create(
            player=user,
            casino=casino,
            stakes="12",
            date="2026-01-01",
            buy_in=100,
        )
        self.client.force_login(user)
        data = {
            "session": session.pk,
            "hero": user.pk,
            "result": "won",
            "effective": "100",
            "hero_card_1": "As",
            "hero_card_2": "Kd",
            "villian_card_1": "10c",
            "villian_card_2": "Jh",
            "hero_position": "BTN",
            "villian_position": "BB",
            "villian_image": "lag",
            "hero_stack": "100",
            "villian_stack": "100",
            "flop1": "",
            "flop2": "",
            "flop3": "",
            "turn": "",
            "river": "",
            "preflop_callers": "0",
            "flop_callers": "",
            "turn_callers": "",
            "river_callers": "",
            "notes": "",
            "actions-TOTAL_FORMS": "4",
            "actions-INITIAL_FORMS": "0",
            "actions-MIN_NUM_FORMS": "0",
            "actions-MAX_NUM_FORMS": "1000",
        }
        entries = (
            ("hero", "bet", "2.00"),
            ("villain", "raise", "6.00"),
            ("hero", "tbet", "18.00"),
            ("villain", "fbet", "48.00"),
        )
        for index, (actor, action, amount) in enumerate(entries):
            data.update({
                f"actions-{index}-street": "PREFLOP",
                f"actions-{index}-actor": actor,
                f"actions-{index}-action": action,
                f"actions-{index}-amount": amount,
            })

        response = self.client.post(
            reverse("hands:add_hand", args=[session.pk]),
            data,
        )

        self.assertEqual(response.status_code, 302)
        hand = Hands.objects.get(session=session)
        actions = list(hand.actions.order_by("sequence"))
        self.assertEqual(
            [(action.actor, action.action, action.amount) for action in actions],
            [
                ("hero", "bet", 2),
                ("villain", "raise", 6),
                ("hero", "tbet", 18),
                ("villain", "fbet", 48),
            ],
        )


class HandDetailViewTests(TestCase):
    def test_detail_shows_cards_and_actions_by_street(self):
        user = get_user_model().objects.create_user(username="hand-detail-test")
        casino = Casino.objects.create(name="Test Casino")
        session = PokerSession.objects.create(
            player=user,
            casino=casino,
            stakes="12",
            date="2026-01-01",
            buy_in=100,
        )
        hand = Hands.objects.create(
            session=session,
            hero=user,
            result="won",
            effective="100",
            hero_card_1="As",
            hero_card_2="Kd",
            villian_card_1="10c",
            villian_card_2="Jh",
            hero_position="BTN",
            villian_position="BB",
            villian_image="lag",
            hero_stack="100",
            villian_stack="100",
            preflop_callers=1,
            flop1="2h",
            flop2="7s",
            flop3="Qc",
            turn="3d",
            river="4c",
        )
        HandAction.objects.bulk_create([
            HandAction(hand=hand, sequence=1, street="PREFLOP", actor="hero", action="raise", amount=4),
            HandAction(hand=hand, sequence=2, street="PREFLOP", actor="villain", action="call", amount=4),
            HandAction(hand=hand, sequence=3, street="FLOP", actor="hero", action="bet", amount=8),
            HandAction(hand=hand, sequence=4, street="FLOP", actor="villain", action="call", amount=8),
            HandAction(hand=hand, sequence=5, street="TURN", actor="hero", action="chk"),
            HandAction(hand=hand, sequence=6, street="TURN", actor="villain", action="chk"),
            HandAction(hand=hand, sequence=7, street="RIVER", actor="hero", action="bet", amount=10),
            HandAction(hand=hand, sequence=8, street="RIVER", actor="villain", action="fd"),
        ])
        self.client.force_login(user)

        response = self.client.get(reverse("hands:hand_detail", args=[hand.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "spades_ace.svg")
        self.assertContains(response, "diamonds_king.svg")
        self.assertContains(response, "Preflop")
        self.assertContains(response, "Flop")
        self.assertContains(response, "Turn")
        self.assertContains(response, "River")
        self.assertContains(response, "Hero raised $4.00")
        self.assertContains(response, "Villain called $4.00")
        self.assertContains(response, "Hero bet $8.00")
        self.assertContains(response, "Villain called $8.00")
        self.assertContains(response, "Hero checked")
        self.assertContains(response, "Villain checked")
        self.assertContains(response, "Hero bet $10.00")
        self.assertContains(response, "Villain folded")
        self.assertContains(response, "1 caller")
