from django.urls import path

from borrowing.views import BorrowingListCreateAPIView, BorrowingRetrieveAPIView

urlpatterns = [
    path("", BorrowingListCreateAPIView.as_view(), name="borrowing-list"),
    path("<int:pk>/", BorrowingRetrieveAPIView.as_view(), name="borrowing-retrieve"),
]

app_name = "borrowing"
