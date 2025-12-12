# Create your tests here.
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from .models import Task


User = get_user_model()


class TaskAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='pass123')
        self.user2 = User.objects.create_user(username='user2', password='pass123')
        self.task = Task.objects.create(owner=self.user, title='Hello', description='World')


    def get_token(self, username='user1', password='pass123'):
        url = reverse('token_obtain_pair')
        resp = self.client.post(url, {'username': username, 'password': password}, format='json')
        return resp.data['access']


    def test_list_tasks_requires_auth(self):
        url = '/api/tasks/'
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 401)


    def test_user_sees_own_tasks(self):
        token = self.get_token()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        resp = self.client.get('/api/tasks/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data['results']), 1)


    def test_cannot_delete_others_task(self):
        token = self.get_token(username='user2')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        url = f'/api/tasks/{self.task.id}/'
        resp = self.client.delete(url)
        self.assertIn(resp.status_code, (403, 404))