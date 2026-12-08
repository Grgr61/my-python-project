from datetime import timedelta
from io import BytesIO

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from catalog.models import Client, Film, Librarian, Loan


FILMS = [
    ("Лунный архив", "lunar-archive", 2024, "Фантастика",
     "Архивист на лунной станции находит запись сигнала, которого нет в журнале наблюдений.", "#172747", "#c5e1fb"),
    ("Маяк на севере", "northern-lighthouse", 2021, "Драма",
     "Смотрительница маяка встречает последнего пассажира парома перед закрытием переправы.", "#18323c", "#e7ae65"),
    ("Последний трамвай", "last-tram", 2023, "Детектив",
     "Кондуктор пытается выяснить, кто каждую ночь оставляет на конечной старые фотографии.", "#3d233a", "#f7b466"),
    ("Шёпот леса", "forest-whisper", 2020, "Приключения",
     "Двое друзей отправляются по заброшенной тропе, нанесённой на карту лесника.", "#14312a", "#c6db92"),
    ("Письма из воды", "letters-from-water", 2022, "Драма",
     "После паводка жители одного двора собирают фрагменты семейного архива.", "#183650", "#8fd9df"),
    ("Точки на карте", "dots-on-map", 2019, "Документальный",
     "Короткие истории людей, живущих возле небольших железнодорожных станций.", "#342a24", "#f4ce90"),
    ("Орбита тишины", "silent-orbit", 2025, "Фантастика",
     "Инженер восстанавливает связь с аппаратом, который перестал отвечать много лет назад.", "#262441", "#f2b5d3"),
    ("Ночной сеанс", "night-screening", 2018, "Комедия",
     "Работники маленького кинотеатра готовят показ для единственного зрителя.", "#402c2b", "#f7dca0"),
]


def make_poster(number, background, accent):
    image = Image.new("RGB", (480, 360), background)
    draw = ImageDraw.Draw(image)
    draw.rectangle((24, 24, 455, 335), outline=accent, width=2)
    if number % 3 == 0:
        draw.ellipse((118, 52, 362, 296), fill=accent)
        draw.ellipse((164, 52, 373, 257), fill=background)
    elif number % 3 == 1:
        draw.polygon([(58, 280), (239, 62), (422, 280)], fill=accent)
        draw.polygon([(145, 280), (239, 160), (335, 280)], fill=background)
    else:
        for offset in range(0, 100, 25):
            draw.arc((92 + offset, 53 + offset, 388 - offset, 308 - offset),
                     start=12 * number, end=281, fill=accent, width=8)
    draw.text((40, 307), f"FILMOTECA / {number:02d}", fill=accent,
              font=ImageFont.load_default(size=16))
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


class Command(BaseCommand):
    help = "Добавить демонстрационные фильмы, клиентов, библиотекарей и выдачи."

    @transaction.atomic
    def handle(self, *args, **options):
        films = []
        for number, (title, slug, year, genre, description, background, accent) in enumerate(FILMS, 1):
            film, _ = Film.objects.get_or_create(slug=slug, defaults={
                "title": title, "year": year, "genre": genre, "description": description,
                "poster": make_poster(number, background, accent), "poster_type": "image/png",
            })
            films.append(film)
        client, _ = Client.objects.get_or_create(email="morozova@example.com",
                                                defaults={"name": "Анна Морозова"})
        other_client, _ = Client.objects.get_or_create(email="sokolov@example.com",
                                                      defaults={"name": "Илья Соколов"})
        librarian, _ = Librarian.objects.get_or_create(employee_number="Ф-001",
                                                       defaults={"name": "Мария Соколова"})
        Librarian.objects.get_or_create(employee_number="Ф-002",
                                        defaults={"name": "Павел Крылов"})

        today = timezone.localdate()
        if not Loan.objects.filter(film=films[1]).exists():
            Loan.objects.create(film=films[1], client=client, librarian=librarian,
                                issued_on=today - timedelta(days=2),
                                due_on=today + timedelta(days=5))
        if not Loan.objects.filter(film=films[2]).exists():
            Loan.objects.create(film=films[2], client=other_client, librarian=librarian,
                                issued_on=today - timedelta(days=10),
                                due_on=today - timedelta(days=3),
                                returned_on=today - timedelta(days=5))
        self.stdout.write(self.style.SUCCESS("Демонстрационные данные готовы."))
