from datetime import date, timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.db.utils import IntegrityError
from django.urls import reverse

from rest_framework.test import APITestCase
from rest_framework import status

from book.models import Book
from borrowing.models import Borrowing
from borrowing.serializers import BorrowingListSerializer, BorrowingRetrieveSerializer


class BorrowingModelTest(TestCase):

    def setUp(self):
        self.today = date.today()
        self.yesterday = self.today - timedelta(days=1)
        self.tomorrow = self.today + timedelta(days=1)

        self.book = Book.objects.create(
            title="test_1",
            author="some_author",
            cover="hard",
            inventory=50,
            daily=15.50,
        )

        self.user = get_user_model().objects.create_user(
            email="test@gmail.com", password="password"
        )

    def test_actual_return_date_can_not_be_less_than_borrow_data(self):
        with self.assertRaisesMessage(
            IntegrityError, "actual_return_date_not_before_borrow_date"
        ):
            Borrowing.objects.create(
                expected_return_date=self.tomorrow,
                actual_return_date=self.yesterday,
                book=self.book,
                user=self.user,
            )

    def test_expected_return_date_can_not_be_less_than_borrow_data(self):
        with self.assertRaisesMessage(
            IntegrityError, "expected_return_date_after_borrow_date"
        ):
            Borrowing.objects.create(
                expected_return_date=self.yesterday,
                actual_return_date=self.tomorrow,
                book=self.book,
                user=self.user,
            )

    def test_delete_book_delete_borrowing(self):
        borrowing = Borrowing.objects.create(
            expected_return_date=self.tomorrow,
            actual_return_date=self.tomorrow,
            book=self.book,
            user=self.user,
        )

        self.book.delete()
        with self.assertRaises(Borrowing.DoesNotExist):
            borrowing.refresh_from_db()

    def test_delete_user_set_null(self):
        borrowing = Borrowing.objects.create(
            expected_return_date=self.tomorrow,
            actual_return_date=self.tomorrow,
            book=self.book,
            user=self.user,
        )

        self.user.delete()

        borrowing.refresh_from_db()

        self.assertEqual(None, borrowing.user)

    def test_create_borrowing_seccess(self):
        borrowing = Borrowing.objects.create(
            borrow_date=self.today,
            expected_return_date=self.tomorrow,
            actual_return_date=None,
            book=self.book,
            user=self.user,
        )
        borrowing_from_db = Borrowing.objects.first()

        self.assertEqual(borrowing, borrowing_from_db)
        self.assertEqual(borrowing, self.user.borrowings.first())
        self.assertEqual(borrowing, self.book.borrowings.first())


class BorrowingAPITest(APITestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="test22@gmail.com", password="password"
        )

        self.book = Book.objects.create(
            title="test_1",
            author="some_author",
            cover="hard",
            inventory=50,
            daily=15.50,
        )

        self.today = date.today()
        self.tomorrow = self.today + timedelta(days=1)

        self.borrowing = Borrowing.objects.create(
            borrow_date=self.today,
            expected_return_date=self.tomorrow,
            actual_return_date=None,
            book=self.book,
            user=self.user,
        )

    def test_borrowing_list_seccess(self):
        serializer = BorrowingListSerializer(self.borrowing)

        url = reverse("borrowing:borrowing-list")

        response = self.client.get(url)

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(1, len(response.data))
        self.assertEqual(serializer.data, response.data[0])

    def test_borrowing_retrieve_seccess(self):
        serializer = BorrowingRetrieveSerializer(self.borrowing)

        url = reverse("borrowing:borrowing-retrieve", kwargs={"pk": self.borrowing.id})

        response = self.client.get(url)

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(serializer.data, response.data)

    def test_borrowing_retrieve_404(self):
        url = reverse("borrowing:borrowing-retrieve", kwargs={"pk": 999})

        response = self.client.get(url)

        self.assertEqual(status.HTTP_404_NOT_FOUND, response.status_code)
