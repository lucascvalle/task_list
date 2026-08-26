from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from tasks.models import Task

LIST_URL = '/api/tasks/'


def detail_url(task):
    return f'/api/tasks/{task.pk}/'


class CreateTaskTests(APITestCase):
    """Regra 1: título vazio ou só espaços -> 400."""

    def test_creates_task_and_returns_it(self):
        response = self.client.post(LIST_URL, {'title': 'Comprar café'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Comprar café')
        self.assertFalse(response.data['done'])
        self.assertEqual(Task.objects.count(), 1)

    def test_rejects_empty_title(self):
        response = self.client.post(LIST_URL, {'title': ''}, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)

    def test_rejects_whitespace_only_title(self):
        response = self.client.post(LIST_URL, {'title': '   '}, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)


class ListTasksTests(APITestCase):
    """Regra 2: mais recentes primeiro."""

    def test_lists_newest_first(self):
        older = Task.objects.create(title='Antiga')
        newer = Task.objects.create(title='Recente')
        # auto_now_add pode dar o mesmo instante às duas; fixa-se a diferença.
        Task.objects.filter(pk=older.pk).update(
            created_at=timezone.now() - timedelta(hours=1)
        )

        response = self.client.get(LIST_URL)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([t['id'] for t in response.data], [newer.pk, older.pk])


class UpdateTaskTests(APITestCase):
    """Regras 3 e 4: só title e done são editáveis."""

    def test_marks_task_as_done(self):
        task = Task.objects.create(title='Comprar café')

        response = self.client.patch(detail_url(task), {'done': True}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertTrue(task.done)

    def test_updates_title(self):
        task = Task.objects.create(title='Comprar café')

        response = self.client.patch(
            detail_url(task), {'title': 'Comprar chá'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertEqual(task.title, 'Comprar chá')

    def test_ignores_client_supplied_created_at(self):
        task = Task.objects.create(title='Comprar café')
        original = task.created_at

        response = self.client.patch(
            detail_url(task),
            {'created_at': '2000-01-01T00:00:00Z'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertEqual(task.created_at, original)


class DeleteTaskTests(APITestCase):
    """Regra 5: hard delete."""

    def test_removes_task(self):
        task = Task.objects.create(title='Comprar café')

        response = self.client.delete(detail_url(task))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)
