from django.utils import timezone
from django.db import transaction
from django.db.models import F

from rest_framework.generics import RetrieveAPIView, ListCreateAPIView, GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework import status

from drf_spectacular.utils import (
    extend_schema_view,
    extend_schema,
    OpenApiParameter,
)

from borrowing.models import Borrowing
from borrowing.serializers import (
    BorrowingListSerializer,
    BorrowingRetrieveSerializer,
    BorrowingCreateSerializer,
)

from book.models import Book


@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter(
                name="is_active",
                description="Filter borrowings by active status (true/false)",
                required=False,
                type=bool,
            ),
            OpenApiParameter(
                name="user_id",
                description="Filter borrowings by user ID (admin only)",
                required=False,
                type=int,
            ),
        ],
        description="List all borrowings for the authenticated user or " \
        "all borrowings if the user is an admin.",
    ),
    post=extend_schema(
        description="Create a new borrowing for the authenticated user.",
    ),
)
class BorrowingListCreateAPIView(ListCreateAPIView):
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return BorrowingCreateSerializer
        return BorrowingListSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        queryset = Borrowing.objects.select_related("book").order_by("borrow_date")

        is_active = self.request.query_params.get("is_active")

        if is_active is not None:
            if is_active.lower() == "true":
                queryset = queryset.filter(actual_return_date__isnull=True)
            if is_active.lower() == "false":
                queryset = queryset.filter(actual_return_date__isnull=False)

        if self.request.user.is_staff:

            user_id = self.request.query_params.get("user_id")

            if user_id is not None:
                queryset = queryset.filter(user_id=user_id)

            return queryset

        return queryset.filter(user=self.request.user)


class BorrowingRetrieveAPIView(RetrieveAPIView):

    queryset = Borrowing.objects.select_related("book")
    serializer_class = BorrowingRetrieveSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        borrowing = super().get_object()

        if borrowing.user != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied(
                {"detail": "You do not have permission to view this borrowing."}
            )

        return borrowing

    def get(self, request, *args, **kwargs):
        """Retrieve a specific borrowing by ID"""
        return self.retrieve(request, *args, **kwargs)


@extend_schema_view(
    post=extend_schema(
        request=None,
        description="Mark a borrowing as returned and update the book's inventory",
        responses={
            200: BorrowingRetrieveSerializer,
            400: ValidationError,
            403: PermissionDenied,
        },
    )
)
class BorrowingReturnAPIView(GenericAPIView):

    serializer_class = BorrowingRetrieveSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Borrowing.objects.select_for_update().select_related("book")

    def post(self, request, *args, **kwargs):
        with transaction.atomic():
            borrowing = self.get_object()

            if borrowing.user != request.user and not request.user.is_staff:
                raise PermissionDenied(
                    {"detail": "You do not have permission to return this borrowing."}
                )

            if borrowing.actual_return_date is not None:
                raise ValidationError(
                    {"detail": "This borrowing has already been returned."}
                )

            borrowing.actual_return_date = timezone.localdate()

            borrowing.save()
            Book.objects.filter(pk=borrowing.book.pk).update(
                inventory=F("inventory") + 1
            )

        serializer = self.get_serializer(borrowing)
        return Response(serializer.data, status=status.HTTP_200_OK)
