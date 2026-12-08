from django import forms
from PIL import Image, UnidentifiedImageError

from .models import Client, Film, Librarian, Loan


class FilmForm(forms.ModelForm):
    poster_upload = forms.ImageField(label="Постер", help_text="PNG или JPEG, до 3 МБ.")

    class Meta:
        model = Film
        fields = ["title", "slug", "year", "genre", "description", "poster_upload"]
        help_texts = {"slug": "Уникальная часть ссылки, например «лунный-архив»."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["poster_upload"].required = not bool(self.instance.poster)

    def clean_poster_upload(self):
        upload = self.cleaned_data["poster_upload"]
        if upload:
            if upload.size > 3 * 1024 * 1024:
                raise forms.ValidationError("Размер постера превышает 3 МБ.")
            try:
                with Image.open(upload) as image:
                    formats = {"PNG": "image/png", "JPEG": "image/jpeg"}
                    self.poster_type = formats.get(image.format)
            except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
                self.poster_type = None
            if not self.poster_type:
                raise forms.ValidationError("Выберите изображение в формате PNG или JPEG.")
            upload.seek(0)
        return upload

    def save(self, commit=True):
        film = super().save(commit=False)
        upload = self.cleaned_data["poster_upload"]
        if upload:
            film.poster = upload.read()
            film.poster_type = self.poster_type
        if commit:
            film.save()
        return film


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ["name", "email"]


class LibrarianForm(forms.ModelForm):
    class Meta:
        model = Librarian
        fields = ["name", "employee_number"]


class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ["film", "client", "librarian", "issued_on", "due_on"]
        widgets = {
            field: forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
            for field in ("issued_on", "due_on")
        }
