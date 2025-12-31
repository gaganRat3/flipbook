from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class PDFDocument(models.Model):
    title = models.CharField(max_length=200)
    pdf_file = models.FileField(upload_to='pdfs/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=True)  # Make all PDFs public by default
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('pdf_viewer', kwargs={'pk': self.pk})


class Flipbook(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='flipbooks')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_public = models.BooleanField(default=False)
    cover_image = models.ImageField(upload_to='covers/', blank=True, null=True)
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('flipbook_detail', kwargs={'pk': self.pk})


class FlipbookPage(models.Model):
    flipbook = models.ForeignKey(Flipbook, on_delete=models.CASCADE, related_name='pages')
    page_number = models.PositiveIntegerField()
    image = models.ImageField(upload_to='pages/')
    title = models.CharField(max_length=200, blank=True)
    content = models.TextField(blank=True)
    
    class Meta:
        ordering = ['page_number']
    
    def __str__(self):
        return f"{self.flipbook.title} - Page {self.page_number}"


class FlipbookSettings(models.Model):
    flipbook = models.OneToOneField(Flipbook, on_delete=models.CASCADE, related_name='settings')
    page_turn_effect = models.CharField(
        max_length=20,
        choices=[
            ('slide', 'Slide'),
            ('flip', 'Flip'),
            ('fade', 'Fade'),
            ('zoom', 'Zoom'),
        ],
        default='flip'
    )
    background_color = models.CharField(max_length=7, default='#ffffff')  # hex color
    enable_download = models.BooleanField(default=True)
    enable_sharing = models.BooleanField(default=True)
    show_navigation = models.BooleanField(default=True)
    auto_flip = models.BooleanField(default=False)
    auto_flip_interval = models.PositiveIntegerField(default=5)  # seconds
    
    def __str__(self):
        return f"Settings for {self.flipbook.title}"


class SharedFlipbook(models.Model):
    flipbook = models.ForeignKey(Flipbook, on_delete=models.CASCADE, related_name='shares')
    share_token = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    view_count = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"Share for {self.flipbook.title}"


class PDFBookmark(models.Model):
    """Model to store bookmarked pages in PDF documents"""
    pdf_document = models.ForeignKey(PDFDocument, on_delete=models.CASCADE, related_name='bookmarks')
    page_number = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('pdf_document', 'page_number')
        ordering = ['page_number']
    
    def __str__(self):
        return f"Bookmark on {self.pdf_document.title} - Page {self.page_number}"