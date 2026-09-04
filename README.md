# Tarefas

Exercício desenvolvido no âmbito de um processo de seleção.

Lista de tarefas com API REST e interface web. Django + Django REST Framework,
SQLite, front-end sem passo de build.

- Desenho e decisões: [ARQUITETURA.txt](ARQUITETURA.txt)
- Como a IA foi usada na construção: [RELATORIO.md](RELATORIO.md)

## Requisitos

Python 3.12 ou superior. Desenvolvido e testado em 3.14.

## Instalar e correr

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Abrir <http://127.0.0.1:8000/>.

## Testes

```bash
python manage.py test
```

## API

| Método | Caminho | Corpo | Resposta |
|---|---|---|---|
| `GET` | `/api/tasks/` | — | `200` + lista |
| `POST` | `/api/tasks/` | `{"title": "..."}` | `201` \| `400` |
| `PATCH` | `/api/tasks/<id>/` | `{"title"?, "done"?}` | `200` \| `400` \| `404` |
| `DELETE` | `/api/tasks/<id>/` | — | `204` \| `404` |

```bash
curl -X POST http://127.0.0.1:8000/api/tasks/ \
     -H 'Content-Type: application/json' \
     -d '{"title": "Comprar café"}'
```

O `ModelViewSet` expõe ainda `GET` de detalhe e `PUT` em `/api/tasks/<id>/`;
ver [ARQUITETURA.txt](ARQUITETURA.txt) §5. Todos abrem no browser — o DRF serve
a sua interface navegável em `/api/tasks/`.
