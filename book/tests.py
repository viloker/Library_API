from django.urls import reverse
from django.contrib.auth import get_user_model

from rest_framework.test import APITestCase
from rest_framework import status

from book.models import Book, BookCoverChoices
from book.serializers import BookListSerializer, BookDetailSerializer


class BookAPITests(APITestCase):
    def setUp(self):
        self.book_data = {
            "title": "test",
            "author": "test",
            "cover": BookCoverChoices.HARD,
            "inventory": 15,
            "daily": 5,
        }
        self.book = Book.objects.create(**self.book_data)

        self.book_list_url = reverse("book:book-list")
        self.book_detail_url = reverse("book:book-detail", args=[self.book.id])

        self.user = get_user_model().objects.create_superuser(
            email="super@email.com", password="strongpassword"
        )

    def test_list_book_success(self) -> None:
        queryset = Book.objects.all()

        serializer = BookListSerializer(queryset, many=True)

        response = self.client.get(self.book_list_url)

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(serializer.data, response.data)

    def test_create_new_book_fail_401(self) -> None:
        data = self.book_data
        data["title"] = "somename"

        response = self.client.post(self.book_list_url, data)

        self.assertEqual(status.HTTP_401_UNAUTHORIZED, response.status_code)

    def test_create_new_book_fail_403(self) -> None:
        user = get_user_model().objects.create_user(
            email="test_book@gmail.com", password="passwordcom"
        )
        self.client.force_authenticate(user=user)

        data = self.book_data
        data["title"] = "new_title"

        response = self.client.post(self.book_list_url, data)

        self.assertEqual(status.HTTP_403_FORBIDDEN, response.status_code)

    def test_book_derail_seccess(self) -> None:

        self.client.force_authenticate(user=self.user)

        serializer = BookDetailSerializer(self.book)
        response = self.client.get(self.book_detail_url)

        self.assertEqual(status.HTTP_200_OK, response.status_code)
        self.assertEqual(serializer.data, response.data)

    def test_admin_create_new_book_seccess(self):
        book_data = self.book_data
        book_data["title"] = "adminbook"

        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.book_list_url, data=book_data)

        self.assertEqual(status.HTTP_201_CREATED, response.status_code)
        self.assertTrue(Book.objects.filter(title="adminbook").exists())

    def test_admin_create_new_book_incorrentc_data_fail(self):
        book_data = self.book_data
        book_data["inventory"] = -1

        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.book_list_url, data=book_data)

        self.assertEqual(status.HTTP_400_BAD_REQUEST, response.status_code)
        self.assertFalse(Book.objects.filter(title="adminbook").exists())

    def test_admin_updata_book_seccess(self):
        book = self.book_data
        book["title"] = "title123"

        self.client.force_authenticate(user=self.user)

        response = self.client.put(self.book_detail_url, data=book)

        self.assertEqual(status.HTTP_200_OK, response.status_code)

    def test_admin_delete_book_seccess(self):

        self.client.force_authenticate(user=self.user)

        response = self.client.delete(self.book_detail_url)

        self.assertEqual(status.HTTP_204_NO_CONTENT, response.status_code)
