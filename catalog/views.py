from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError, transaction
from django.db.models import Exists, OuterRef
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe
from django.views.generic import CreateView, DetailView, ListView

from .forms import ClientForm, FilmForm, LibrarianForm, LoanForm
from .models import Client, Film, Librarian, Loan


def film_catalog():
    return Film.objects.defer("poster").annotate(
        on_loan=Exists(Loan.objects.filter(film=OuterRef("pk"), returned_on__isnull=True)),
    )


class FilmList(ListView):
    template_name = "catalog/films.html"
    paginate_by = 6

    def get_queryset(self):
        return film_catalog()


class FilmDetail(DetailView):
    template_name = "catalog/film.html"

    def get_queryset(self):
        return film_catalog()


@require_safe
def poster(request, slug):
    film = get_object_or_404(Film.objects.only("poster", "poster_type"), slug=slug)
    response = HttpResponse(bytes(film.poster), content_type=film.poster_type)
    response["X-Content-Type-Options"] = "nosniff"
    return response


class DirectoryList(LoginRequiredMixin, ListView):
    paginate_by = 10
    template_name = "catalog/directory.html"


class ClientList(DirectoryList):
    model = Client
    extra_context = {"title": "Клиенты", "add_url": "client_add", "directory": "clients"}


class LibrarianList(DirectoryList):
    model = Librarian
    extra_context = {"title": "Библиотекари", "add_url": "librarian_add", "directory": "librarians"}


class LoanList(DirectoryList):
    template_name = "catalog/loans.html"

    def get_queryset(self):
        return Loan.objects.select_related("film", "client", "librarian").defer("film__poster")


class EntryCreate(LoginRequiredMixin, CreateView):
    template_name = "catalog/form.html"


class FilmCreate(EntryCreate):
    form_class = FilmForm
    extra_context = {"title": "Добавить фильм"}


class ClientCreate(EntryCreate):
    form_class = ClientForm
    success_url = reverse_lazy("clients")
    extra_context = {"title": "Добавить клиента"}


class LibrarianCreate(EntryCreate):
    form_class = LibrarianForm
    success_url = reverse_lazy("librarians")
    extra_context = {"title": "Добавить библиотекаря"}


class LoanCreate(EntryCreate):
    form_class = LoanForm
    success_url = reverse_lazy("loans")
    extra_context = {"title": "Оформить выдачу"}

    def get_initial(self):
        initial = super().get_initial()
        slug = self.request.GET.get("film")
        if slug:
            initial["film"] = get_object_or_404(Film, slug=slug).pk
        return initial

    def form_valid(self, form):
        try:
            with transaction.atomic():
                return super().form_valid(form)
        except IntegrityError:
            if not Loan.objects.filter(film=form.cleaned_data["film"], returned_on__isnull=True).exists():
                raise
            form.add_error("film", "Этот фильм уже выдан.")
            return self.form_invalid(form)


@login_required
@require_POST
def return_loan(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    changed = Loan.objects.filter(pk=loan.pk, returned_on__isnull=True).update(
        returned_on=timezone.localdate(),
    )
    if changed:
        messages.success(request, "Возврат зарегистрирован.")
    return redirect("loans")


class Register(CreateView):
    form_class = UserCreationForm
    template_name = "catalog/form.html"
    success_url = reverse_lazy("login")
    extra_context = {"title": "Регистрация"}

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Аккаунт создан. Теперь войдите.")
        return response
