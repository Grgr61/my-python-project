from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from catalog import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.FilmList.as_view(), name="films"),
    path("catalog/add/", views.FilmCreate.as_view(), name="film_add"),
    path("films/<str:slug>/", views.FilmDetail.as_view(), name="film_detail"),
    path("posters/<str:slug>/", views.poster, name="poster"),
    path("clients/", views.ClientList.as_view(), name="clients"),
    path("clients/add/", views.ClientCreate.as_view(), name="client_add"),
    path("librarians/", views.LibrarianList.as_view(), name="librarians"),
    path("librarians/add/", views.LibrarianCreate.as_view(), name="librarian_add"),
    path("loans/", views.LoanList.as_view(), name="loans"),
    path("loans/add/", views.LoanCreate.as_view(), name="loan_add"),
    path("loans/<int:pk>/return/", views.return_loan, name="loan_return"),
    path("accounts/register/", views.Register.as_view(), name="register"),
    path("accounts/login/", LoginView.as_view(
        template_name="catalog/form.html", extra_context={"title": "Вход"},
    ), name="login"),
    path("accounts/logout/", LogoutView.as_view(), name="logout"),
]
