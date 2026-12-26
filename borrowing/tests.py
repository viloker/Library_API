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
        self.admin = get_user_model().objects.create_superuser(
            email="admin@gmail.com", password="password"
        )
        self.user = get_user_model().objects.create_user(
            email="test22@gmail.com", password="password"
        )
        self.client.force_authenticate(user=self.user)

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

    def test_borrowing_retrieve_not_authenticated_fail_401(self):
        self.client.force_authenticate(user=None)

        url = reverse("borrowing:borrowing-retrieve", kwargs={"pk": self.borrowing.id})

        response = self.client.get(url)

        self.assertEqual(status.HTTP_401_UNAUTHORIZED, response.status_code)

    def test_borrowing_retrieve_from_other_user_fail_403(self):
        borrowing = Borrowing.objects.create(
            borrow_date=self.today,
            expected_return_date=self.tomorrow,
            actual_return_date=None,
            book=self.book,
            user=self.admin,
        )

        url = reverse("borrowing:borrowing-retrieve", kwargs={"pk": borrowing.id})

        response = self.client.get(url)

        self.assertEqual(status.HTTP_403_FORBIDDEN, response.status_code)

    def test_borrowing_retrieve_404(self):
        url = reverse("borrowing:borrowing-retrieve", kwargs={"pk": 999})

        response = self.client.get(url)

        self.assertEqual(status.HTTP_404_NOT_FOUND, response.status_code)

    def test_borrowing_create_seccess(self):
        data = {
            "expected_return_date": str(self.tomorrow),
            "book": self.book.title,
        }

        expected_book_inventory = self.book.inventory - 1
        url = reverse("borrowing:borrowing-list")

        response = self.client.post(url, data=data)

        self.book.refresh_from_db()

        self.assertEqual(status.HTTP_201_CREATED, response.status_code)
        self.assertEqual(2, Borrowing.objects.count())
        self.assertEqual(self.user, Borrowing.objects.last().user)
        self.assertEqual(self.book, Borrowing.objects.last().book)

        self.assertEqual(expected_book_inventory, self.book.inventory)

    def test_borrowing_create_expected_return_date_yesterday_fail_400(self):
        yesterday = self.today - timedelta(days=1)

        data = {
            "expected_return_date": str(yesterday),
            "book": self.book.title,
        }

        url = reverse("borrowing:borrowing-list")

        response = self.client.post(url, data=data)

        self.assertEqual(status.HTTP_400_BAD_REQUEST, response.status_code)
        self.assertEqual(1, Borrowing.objects.count())

    def test_borrowing_create_not_valid_book_fail_400(self):
        data = {
            "expected_return_date": str(self.tomorrow),
            "book": "not_valid_book",
        }

        url = reverse("borrowing:borrowing-list")

        response = self.client.post(url, data=data)

        self.assertEqual(status.HTTP_400_BAD_REQUEST, response.status_code)
        self.assertEqual(1, Borrowing.objects.count())

    def test_borrowing_create_without_user(self):
        self.client.force_authenticate(user=None)

        data = {
            "expected_return_date": str(self.tomorrow),
            "book": self.book.title,
        }

        url = reverse("borrowing:borrowing-list")

        response = self.client.post(url, data=data)

        self.assertEqual(status.HTTP_401_UNAUTHORIZED, response.status_code)
        self.assertEqual(1, Borrowing.objects.count())

    def test_borrowing_filter_is_active_true(self):
        url = reverse("borrowing:borrowing-list") + "?is_active=true"

        response = self.client.get(url)

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(1, len(response.data))

    def test_borrowing_filter_is_active_false(self):
        Borrowing.objects.create(
            borrow_date=self.today,
            expected_return_date=self.tomorrow,
            actual_return_date=self.today,
            book=self.book,
            user=self.user,
        )

        url = reverse("borrowing:borrowing-list") + "?is_active=false"

        response = self.client.get(url)

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(1, len(response.data))

    def test_borrowing_filter_is_active_not_valid_value(self):
        url = reverse("borrowing:borrowing-list") + "?is_active=not_valid_value"

        response = self.client.get(url)

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(1, len(response.data))

    def test_borrowing_filter_user_id(self):
        self.client.force_authenticate(user=self.admin)

        url = reverse("borrowing:borrowing-list") + f"?user_id={self.user.id}"

        response = self.client.get(url)
        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(1, len(response.data))

    def test_borrowing_list_by_admin_user(self):
        Borrowing.objects.create(
            borrow_date=self.today,
            expected_return_date=self.tomorrow,
            actual_return_date=None,
            book=self.book,
            user=None,
        )

        self.client.force_authenticate(user=self.admin)

        url = reverse("borrowing:borrowing-list")

        response = self.client.get(url)

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(2, len(response.data))

    def test_borrowing_return_success(self):
        url = reverse("borrowing:borrowing-return", kwargs={"pk": self.borrowing.id})

        response = self.client.post(url)

        self.borrowing.refresh_from_db()

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertIsNotNone(self.borrowing.actual_return_date)
        self.assertEqual(50, self.book.inventory)

    def test_borrowing_return_already_returned_fail_400(self):
        self.borrowing.actual_return_date = self.today
        self.borrowing.save()

        url = reverse("borrowing:borrowing-return", kwargs={"pk": self.borrowing.id})

        response = self.client.post(url)

        self.assertEqual(status.HTTP_400_BAD_REQUEST, response.status_code)

    def test_borrowing_return_from_other_user_fail_403(self):
        borrowing = Borrowing.objects.create(
            borrow_date=self.today,
            expected_return_date=self.tomorrow,
            actual_return_date=None,
            book=self.book,
            user=self.admin,
        )

        url = reverse("borrowing:borrowing-return", kwargs={"pk": borrowing.id})

        response = self.client.post(url)

        self.assertEqual(status.HTTP_403_FORBIDDEN, response.status_code)
