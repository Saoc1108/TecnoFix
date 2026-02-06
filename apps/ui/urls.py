from django.urls import path
from .views import CreateOSPage, EligibleListPage
urlpatterns = [
    path("os-create/", CreateOSPage.as_view(), name="ui-os-create"),
    path("eligible/", EligibleListPage.as_view(), name="ui-eligible"),
]
