from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Film(models.Model):
    title = models.CharField("Название", max_length=160)
    slug = models.SlugField("Адрес страницы", max_length=160, unique=True, allow_unicode=True)
    year = models.PositiveSmallIntegerField("Год выпуска", validators=[
        MinValueValidator(1888), MaxValueValidator(2100),
    ])
    genre = models.CharField("Жанр", max_length=80)
    description = models.TextField("Описание")
    poster = models.BinaryField("Постер")
    poster_type = models.CharField(max_length=20, editable=False)

    class Meta:
        ordering = ["title", "pk"]
        verbose_name = "фильм"
        verbose_name_plural = "фильмы"

    def __str__(self):
        return f"{self.title} ({self.year})"

    def get_absolute_url(self):
        return reverse("film_detail", kwargs={"slug": self.slug})


class Client(models.Model):
    name = models.CharField("ФИО", max_length=160)
    email = models.EmailField("Электронная почта", unique=True)

    class Meta:
        ordering = ["name", "pk"]
        verbose_name = "клиент"
        verbose_name_plural = "клиенты"

    def __str__(self):
        return self.name


class Librarian(models.Model):
    name = models.CharField("ФИО", max_length=160)
    employee_number = models.CharField("Табельный номер", max_length=30, unique=True)

    class Meta:
        ordering = ["name", "pk"]
        verbose_name = "библиотекарь"
        verbose_name_plural = "библиотекари"

    def __str__(self):
        return self.name


class Loan(models.Model):
    film = models.ForeignKey(Film, on_delete=models.PROTECT, related_name="loans", verbose_name="Фильм")
    client = models.ForeignKey(Client, on_delete=models.PROTECT, verbose_name="Клиент")
    librarian = models.ForeignKey(Librarian, on_delete=models.PROTECT, verbose_name="Библиотекарь")
    issued_on = models.DateField("Дата выдачи", default=timezone.localdate)
    due_on = models.DateField("Срок возврата")
    returned_on = models.DateField("Дата возврата", blank=True, null=True)

    class Meta:
        ordering = ["-issued_on", "-pk"]
        verbose_name = "выдача"
        verbose_name_plural = "журнал выдачи"
        constraints = [
            models.UniqueConstraint(fields=["film"], condition=models.Q(returned_on__isnull=True),
                                    name="one_active_loan_per_film"),
            models.CheckConstraint(condition=models.Q(due_on__gte=models.F("issued_on")),
                                   name="due_after_issue"),
            models.CheckConstraint(condition=models.Q(returned_on__isnull=True)
                                   | models.Q(returned_on__gte=models.F("issued_on")),
                                   name="return_after_issue"),
        ]

    def __str__(self):
        return f"{self.film} — {self.client}"

    def clean(self):
        errors = {}
        if self.issued_on and self.issued_on > timezone.localdate():
            errors["issued_on"] = "Дата выдачи не может быть позже сегодняшней."
        if self.issued_on and self.due_on and self.due_on < self.issued_on:
            errors["due_on"] = "Срок возврата должен быть не раньше даты выдачи."
        if self.returned_on and (self.returned_on > timezone.localdate()
                                 or self.issued_on and self.returned_on < self.issued_on):
            errors["returned_on"] = "Дата возврата должна быть между датой выдачи и сегодняшней датой."
        if self.film_id and not self.returned_on and Loan.objects.filter(
            film_id=self.film_id, returned_on__isnull=True,
        ).exclude(pk=self.pk).exists():
            errors["film"] = "Этот фильм уже выдан."
        if errors:
            raise ValidationError(errors)
