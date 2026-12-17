from django.db import migrations, models


def fill_titles(apps, schema_editor):
    Hands = apps.get_model('hands', 'Hands')
    labels = dict(Hands._meta.get_field('hero_card_1').flatchoices)
    for hand in Hands.objects.all().only('pk', 'hero_card_1', 'hero_card_2'):
        card_1 = labels.get(hand.hero_card_1, hand.hero_card_1)
        card_2 = labels.get(hand.hero_card_2, hand.hero_card_2)
        Hands.objects.filter(pk=hand.pk).update(title=f"Hand #{hand.pk} - {card_1} {card_2}")


class Migration(migrations.Migration):

    dependencies = [
        ('hands', '0004_remove_hands_flop_action_h_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='hands',
            name='title',
            field=models.CharField(blank=True, editable=False, max_length=100, null=True),
        ),
        migrations.RunPython(fill_titles, migrations.RunPython.noop),
    ]
