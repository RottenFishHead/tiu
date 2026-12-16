from django.contrib import admin
from hands.models import Hands

class HandsAdmin(admin.ModelAdmin):
    list_display = ('session','hero', 'result',)
    search_fields = ('hero',)

admin.site.register(Hands, HandsAdmin)
