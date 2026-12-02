from django.urls import path

from . import views

app_name = "cart"

urlpatterns = [
    path("", views.cart_detail, name="detail"),
    path("add/<int:pk>/", views.cart_add, name="add"),
    path("item/<int:item_id>/update/", views.cart_update, name="update"),
    path("item/<int:item_id>/remove/", views.cart_remove, name="remove"),
]
