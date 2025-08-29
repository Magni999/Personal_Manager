from django.urls import path
from transactions import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("home/", views.home, name="home"),
    path(
        "login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"
    ),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("signup/", views.signup, name="signup"),
    path("add/", views.transaction_create, name="transactions_create"),
    path("transactions/", views.transactions_list, name="transactions_list"),
    path("<int:pk>/", views.transaction_detail, name="transaction_detail"),
    path("edit/<int:pk>", views.transaction_edit, name="transaction_edit"),
    path("delete/<int:pk>", views.transaction_delete, name="transaction_delete"),
    path("dashboard/", views.transaction_dashboard, name="dashboard"),
    path(
        "delete_ajax/<int:pk>/",
        views.transaction_delete_ajax,
        name="transaction_delete_ajax",
    ),
    path("api/summary/monthly/", views.api_summary_monthly, name="api_summary_monthly"),
]
