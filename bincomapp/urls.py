from django.urls import path
from bincomapp import views

urlpatterns = [
    path("", views.polling_unit, name="pu"),
    path("lga/", views.lga_total, name="lga"),
    path("new/", views.new_unit, name="new"),
]
