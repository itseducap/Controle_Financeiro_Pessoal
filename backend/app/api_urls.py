from django.urls import path

from . import api_views

urlpatterns = [
    path("auth/csrf/", api_views.csrf_token),
    path("auth/login/", api_views.sign_in),
    path("auth/register/", api_views.register_first_user),
    path("auth/logout/", api_views.sign_out),
    path("dashboard/", api_views.dashboard),
    path("accounts/", api_views.accounts),
    path("accounts/<int:account_id>/", api_views.update_account),
    path("transactions/", api_views.transactions),
    path("goals/", api_views.goals),
    path("budgets/<str:month>/", api_views.budgets),
]
