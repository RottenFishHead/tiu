from django.contrib import admin
from .models import Post, Comment
from thisisus.user_choices import (
    HideUserChoicesAdminMixin,
    HideUserRelatedFieldListFilter,
)


@admin.register(Post)
class PostAdmin(HideUserChoicesAdminMixin, admin.ModelAdmin):
    list_display = ['title', 'slug', 'author', 'publish', 'status']
    list_filter = [
        'status',
        'created',
        'publish',
        ('author', HideUserRelatedFieldListFilter),
    ]
    search_fields = ['title', 'body']
    prepopulated_fields = {'slug': ('title',)}
    raw_id_fields = ['author']
    date_hierarchy = 'publish'
    ordering = ['status', 'publish']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'post', 'created', 'active']
    list_filter = ['active', 'created', 'updated']
    search_fields = ['name', 'email', 'body']