from django.urls import path

from borrowing.views import BorrowingListAPIView, BorrowingRetrieveAPIView

urlpatterns = [
    path("", BorrowingListAPIView.as_view(), name="borrowing-list"),
    path("<int:pk>/", BorrowingRetrieveAPIView.as_view(), name="borrowing-retrieve"),
]

app_name = "borrowing"
