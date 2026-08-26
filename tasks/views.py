from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import viewsets

from tasks.models import Task
from tasks.serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    # Nota: sem paginação — juntar PageNumberPagination se a lista crescer.


@ensure_csrf_cookie
def index(request):
    return render(request, 'tasks/index.html')
