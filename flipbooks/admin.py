from django.contrib import admin
from .models import Flipbook, FlipbookPage, FlipbookSettings, SharedFlipbook, PDFDocument


@admin.register(PDFDocument)
class PDFDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'uploaded_at', 'is_public']
    list_filter = ['uploaded_at', 'is_public']
    search_fields = ['title']
    date_hierarchy = 'uploaded_at'


@admin.register(Flipbook)
class FlipbookAdmin(admin.ModelAdmin):
    list_display = ['title', 'owner', 'created_at', 'is_public']
    list_filter = ['created_at', 'updated_at', 'is_public', 'owner']
    search_fields = ['title', 'owner__username']


@admin.register(FlipbookPage)
class FlipbookPageAdmin(admin.ModelAdmin):
    list_display = ['flipbook', 'page_number', 'title']
    list_filter = ['flipbook', 'page_number']
    search_fields = ['flipbook__title', 'title']