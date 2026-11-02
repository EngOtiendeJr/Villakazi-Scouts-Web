from django.urls import path, include
from . import views

urlpatterns = [
    path("", views.marketplace, name="marketplace"),
    path("products/", views.products, name="marketplace_products"),
    path("services/", views.services, name="marketplace_services"),
]
