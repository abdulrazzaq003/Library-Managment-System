from django.contrib import admin
from .models import Book, Profile

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'status', 'borrower', 'borrowed_at')
    list_filter = ('status', 'author')

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'library_id', 'is_librarian')
    search_fields = ('user__username', 'library_id')
