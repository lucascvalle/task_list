const API = '/api/tasks/';

const form = document.getElementById('new-task');
const list = document.getElementById('list');
const empty = document.getElementById('empty');
const errorBox = document.getElementById('error');

// Cookie posto pelo @ensure_csrf_cookie na view da página (ARQUITETURA.txt §6).
const csrfToken = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)?.[1] ?? '';

async function api(method, url, body) {
  const response = await fetch(url, {
    method,
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
    body: body && JSON.stringify(body),
  });
  if (!response.ok) throw new Error(await response.text());
  return response.status === 204 ? null : response.json();
}

function taskRow(task) {
  const check = document.createElement('input');
  check.type = 'checkbox';
  check.checked = task.done;
  check.addEventListener('change', () =>
    refresh(() => api('PATCH', `${API}${task.id}/`, { done: check.checked })));

  const label = document.createElement('label');
  // textContent, não innerHTML: o título é input do utilizador.
  label.append(check, document.createTextNode(task.title));

  const remove = document.createElement('button');
  remove.type = 'button';
  remove.className = 'delete';
  remove.textContent = '\u00d7';
  remove.setAttribute('aria-label', `Remover ${task.title}`);
  remove.addEventListener('click', () =>
    refresh(() => api('DELETE', `${API}${task.id}/`)));

  const li = document.createElement('li');
  li.classList.toggle('done', task.done);
  li.append(label, remove);
  return li;
}

function showError(error) {
  errorBox.textContent = readableError(error);
  errorBox.hidden = false;
}

// Não há cópia local do estado. O redesenho corre sempre, incluindo depois de
// a mutação falhar: é o que repõe a checkbox, que o browser já virou antes de
// o handler `change` sequer correr.
// Nota: sem sequenciamento — dois cliques quase simultâneos podem
// redesenhar por ordem trocada. Serializar se chegar a notar-se.
async function refresh(mutate) {
  errorBox.hidden = true;
  if (mutate) await mutate().catch(showError);
  await api('GET', API)
    .then((tasks) => {
      list.replaceChildren(...tasks.map(taskRow));
      empty.hidden = tasks.length > 0;
    })
    .catch(showError);
}

function readableError(error) {
  try {
    // `detail` é a mensagem interna do DRF (404, 403), em inglês: não é texto de
    // interface. Os erros de validação vêm por campo e já traduzidos.
    const { detail, ...fields } = JSON.parse(error.message);
    return Object.values(fields).flat()[0] ?? 'Ocorreu um erro.';
  } catch {
    return 'Não foi possível contactar o servidor.';
  }
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  const title = form.elements.title.value.trim();
  if (!title) return;
  // Limpa já: esperar pela resposta deixava o texto anterior no campo, e o
  // que se escrevesse a seguir era concatenado ao fim dele.
  form.reset();
  refresh(() =>
    api('POST', API, { title }).catch((error) => {
      form.elements.title.value = title;
      throw error;
    }));
});

refresh();
