from django import forms
from .models import Flipbook, FlipbookPage


class FlipbookForm(forms.ModelForm):
    class Meta:
        model = Flipbook
        fields = ['title', 'description', 'is_public', 'cover_image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_public': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'cover_image': forms.FileInput(attrs={'class': 'form-control'}),
        }


class FlipbookPageForm(forms.ModelForm):
    class Meta:
        model = FlipbookPage
        fields = ['image', 'title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }