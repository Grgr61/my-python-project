from django.contrib import admin

from .forms import FilmForm
from .models import Client, Film, Librarian, Loan

admin.site.site_header = "Управление фильмотекой"


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    form = FilmForm
    list_display = ["title", "year", "genre"]
    list_filter = ["genre", "year"]
    search_fields = ["title"]
    prepopulated_fields = {"slug": ["title"]}


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ["name", "email"]
    search_fields = ["name", "email"]


@admin.register(Librarian)
class LibrarianAdmin(admin.ModelAdmin):
    list_display = ["name", "employee_number"]
    search_fields = ["name", "employee_number"]


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ["film", "client", "librarian", "issued_on", "due_on", "returned_on"]
    list_filter = ["issued_on", "returned_on"]
    search_fields = ["film__title", "client__name", "librarian__name"]
    list_select_related = ["film", "client", "librarian"]
