from django.urls import path

from . import views

app_name = "builder"

urlpatterns = [
    path("", views.builder_page, name="page"),
    path("api/options/<slug:slot>/", views.api_options, name="options"),
    path("api/check/", views.api_check, name="check"),
    path("api/add-to-cart/", views.api_add_to_cart, name="add_to_cart"),
    path("api/save/", views.api_save, name="save"),
    path("api/reset/", views.api_reset, name="reset"),
    path("mine/", views.my_builds, name="mine"),
    path("mine/<int:pk>/delete/", views.build_delete, name="delete"),
    path("mine/<int:pk>/to-cart/", views.build_to_cart, name="to_cart"),
]
