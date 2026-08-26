from django.urls import include, path
from rest_framework.routers import SimpleRouter

from tasks import views

router = SimpleRouter()
router.register('tasks', views.TaskViewSet)

urlpatterns = [
    path('', views.index, name='index'),
    path('api/', include(router.urls)),
]
