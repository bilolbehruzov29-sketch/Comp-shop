from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("orders/<str:number>/pay/", views.pay, name="pay"),
    path("receipts/<int:pk>/", views.receipt_file, name="receipt"),
]
