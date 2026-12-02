from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.index, name="index"),
    path("orders/", views.orders, name="orders"),
    path("orders/<str:number>/", views.order_detail, name="order"),
    path("orders/<str:number>/status/", views.order_status, name="order_status"),
    path("orders/<str:number>/payment/", views.order_payment, name="order_payment"),
    path("orders/<str:number>/cash/", views.order_cash, name="order_cash"),
    path("orders/<str:number>/delivery/", views.order_delivery, name="order_delivery"),
    path("payments/", views.payments, name="payments"),
    path("deliveries/", views.deliveries, name="deliveries"),
    path("cities/", views.cities, name="cities"),
    path("products/", views.products, name="products"),
    path("products/new/", views.product_edit, name="product_add"),
    path("products/<int:pk>/", views.product_edit, name="product_edit"),
    path("products/<int:pk>/quick/", views.product_quick_update, name="product_quick"),
    path("categories/", views.categories, name="categories"),
    path("categories/new/", views.category_edit, name="category_add"),
    path("categories/<int:pk>/", views.category_edit, name="category_edit"),
    path("users/", views.users, name="users"),
    path("users/<int:pk>/", views.user_update, name="user_update"),
    path("bank/", views.bank_accounts, name="bank_accounts"),
    path("bank/<int:pk>/", views.bank_accounts, name="bank_account_edit"),
]
