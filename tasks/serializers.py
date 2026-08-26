from rest_framework import serializers

from tasks.models import Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'done', 'created_at']
        # Regras 1 e 3 (ver ARQUITETURA.txt §4) são o comportamento por omissão
        # do ModelSerializer: `title` rejeita vazio e espaços, `id` e
        # `created_at` são só de leitura. Validar à mão seria reimplementá-las.
