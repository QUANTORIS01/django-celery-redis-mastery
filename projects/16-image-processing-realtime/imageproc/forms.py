from django import forms
from .models import ImageUpload


class ImageUploadForm(forms.ModelForm):
    class Meta:
        model = ImageUpload
        fields = ["original"]
        widgets = {"original": forms.FileInput(attrs={"accept": "image/*"})}
