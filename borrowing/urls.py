from django.urls import path

from borrowing.views import (
    BorrowingListCreateAPIView,
    BorrowingRetrieveAPIView,
    BorrowingReturnAPIView,
)

urlpatterns = [
    path("", BorrowingListCreateAPIView.as_view(), name="borrowing-list"),
    path("<int:pk>/", BorrowingRetrieveAPIView.as_view(), name="borrowing-retrieve"),
    path("<int:pk>/return/", BorrowingReturnAPIView.as_view(), name="borrowing-return"),
]

app_name = "borrowing"
