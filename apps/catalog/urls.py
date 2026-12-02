from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("catalog/", views.catalog_index, name="index"),
    path("catalog/<slug:slug>/", views.category_detail, name="category"),
    path("product/<slug:slug>/", views.product_detail, name="product"),
    path("product/<slug:slug>/review/", views.submit_review, name="review"),
    path("favorites/", views.favorites, name="favorites"),
    path("favorites/toggle/<int:pk>/", views.toggle_favorite, name="toggle_favorite"),
]
