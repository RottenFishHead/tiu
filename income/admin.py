# yourapp/admin.py
from django.contrib import admin
from .models import Income, Source
from thisisus.user_choices import (
    HideUserChoicesAdminMixin,
    HideUserRelatedFieldListFilter,
)

@admin.register(Income)
class IncomeAdmin(HideUserChoicesAdminMixin, admin.ModelAdmin):
    list_display = ('amount', 'user', 'created')
    search_fields = ('amount', 'user__username')
    list_filter = ('source', ('user', HideUserRelatedFieldListFilter), 'created')
    date_hierarchy = 'created'


class SourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'created')


admin.site.register(Source, SourceAdmin)