from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Todo


class TodoApiTests(APITestCase):
    def test_create_todo_trims_title(self):
        url = reverse("todo-list")
        response = self.client.post(url, {"title": "  Learn DRF  "}, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "Learn DRF")

    def test_create_todo_rejects_empty_title(self):
        url = reverse("todo-list")
        response = self.client.post(url, {"title": "   "}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)

    def test_filter_todos_by_completed(self):
        Todo.objects.create(title="Done task", completed=True)
        Todo.objects.create(title="Open task", completed=False)

        url = f"{reverse('todo-list')}?completed=true"
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertTrue(response.data[0]["completed"])

    def test_toggle_action(self):
        todo = Todo.objects.create(title="Toggle me", completed=False)
        url = reverse("todo-toggle", kwargs={"pk": todo.pk})

        response = self.client.post(url, format="json")
        todo.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(todo.completed)

    def test_stats_action(self):
        Todo.objects.create(title="A", completed=False)
        Todo.objects.create(title="B", completed=True)
        Todo.objects.create(title="C", completed=True)

        url = reverse("todo-stats")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total"], 3)
        self.assertEqual(response.data["completed"], 2)
        self.assertEqual(response.data["pending"], 1)

    def test_clear_completed_action(self):
        Todo.objects.create(title="A", completed=False)
        Todo.objects.create(title="B", completed=True)
        Todo.objects.create(title="C", completed=True)

        url = reverse("todo-clear-completed")
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["deleted"], 2)
        self.assertEqual(Todo.objects.count(), 1)
