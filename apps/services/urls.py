from django.urls import path
from .views import CreateOSView, AssignOSView, ReturnOSView, OrdersQueryView, EligibleForAbandonmentView, MarkAbandonedView

urlpatterns = [
    path("create/", CreateOSView.as_view(), name="os-create"),
    path("assign/", AssignOSView.as_view(), name="os-assign"),
    path("return/", ReturnOSView.as_view(), name="os-return"),
    path("query/", OrdersQueryView.as_view(), name="os-query"),
    path("eligible-for-abandonment/", EligibleForAbandonmentView.as_view(), name="os-eligible"),
    path("mark-abandoned/", MarkAbandonedView.as_view(), name="os-mark-abandoned"),
]
