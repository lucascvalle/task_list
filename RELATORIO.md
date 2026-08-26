# Relatório de processo

O que a IA fez neste projeto, o que foi recusado, e onde errou.

A especificação que serviu de entrada é o [ARQUITETURA.txt](ARQUITETURA.txt),
escrito antes de existir código. Este relatório não a repete: quando a razão
de uma decisão já lá está, remete-se para a secção.

---

## 1. Ferramentas e modelos

| Ferramenta | Modelo | Fases |
|---|---|---|
| Claude Code (CLI) | Claude Opus 5 | F1 a F4, F6 — construção e escrita |
| Subagente de revisão | Claude Sonnet 5 | F5 — revisão independente |
| Extensão Chrome do Claude | — | F4 — condução da interface |

O revisor da F5 correu numa sessão separada. Recebeu o `ARQUITETURA.txt` e os
ficheiros, e nada do raciocínio de quem escreveu o código.

A F0 não entra na tabela porque não houve geração: `django-admin startproject`
e `startapp` produziram a estrutura, e o `config/settings.py` é o ficheiro
desse comando com três alterações — dois apps acrescentados, o `admin`
retirado.

## 2. Método

O `ARQUITETURA.txt` foi entregue inteiro como prompt inicial, com a instrução
de seguir a secção 7 por ordem e de não acrescentar nada da secção 8. As oito
fases correram nessa sequência, e cada uma só avançou depois de o critério de
pronto ser verificado.

O que isso rendeu, medido:

| Critério de pronto | Travou? |
|---|---|
| F2 — todos os testes falham pelo motivo certo | não |
| F3 — F2 passa | não: passou à primeira |
| F4 — CRUD completo verificado no browser | **sim, uma vez** |
| F5 — o segundo modelo não encontra problemas válidos | **sim, uma vez** |

Os dois defeitos da secção 5 são exatamente esses dois bloqueios. Nenhum foi
encontrado a reler código.

## 3. Prompts

### F1 a F4 — o prompt principal

O corpo do prompt foi o `ARQUITETURA.txt` completo, precedido de:

> "Lê o ARQUITETURA.txt. Constrói o projeto que ele descreve, seguindo a
> sequência da secção 7 por ordem. Não acrescentes nada do que a secção 8
> exclui."

**Resultado:** projeto completo até à interface, sem uma pergunta de
clarificação. Três decisões que um modelo costuma tomar sozinho ficaram como
o documento manda — nada de validação manual no serializer, `SimpleRouter` em
vez de `DefaultRouter`, e o CSRF resolvido com `@ensure_csrf_cookie`.

### F4 — verificação

> "Abre no browser e usa a interface a sério: criar, marcar, remover, e forçar
> um erro do servidor. Não te fies nos testes, eles não cobrem DOM."

**Resultado:** o defeito 5a, que apareceu ao criar três tarefas seguidas.

### F5 — revisão adversarial

> "Este projeto é deliberadamente mínimo. A secção 8 lista o que foi excluído
> de propósito. NÃO proponhas paginação, autenticação, soft-delete, campos
> extra, Docker, CI, uma camada de serviço ou uma framework de JS. Propor
> âmbito excluído é um achado errado. (...) Se não encontrares nada numa
> categoria, diz 'nenhum'. Uma revisão vazia é um resultado válido. Não
> inventes achados para parecer minucioso."

**Resultado:** o defeito 5b, uma divergência entre a tabela de endpoints e as
rotas que o router cria mesmo, e um teste em falta. Reportou "nenhum" em
segurança e em over-engineering.

As últimas três frases foram as que mais renderam. Sem elas, um revisor
automático devolve sugestões de âmbito que já tinham sido recusadas por
escrito, e o resultado é ruído em vez de revisão.

## 4. O que ficou como a IA gerou, e o que não

**Aceite sem edições:** `models.py`, `serializers.py`, `views.py`, `urls.py`.
Gerados contra os testes já escritos, passaram os sete à primeira. O CSS
também.

**Corrigido ou recusado — tudo em revisão manual do código gerado:**

| O quê | Correção |
|---|---|
| `read_only_fields = ['id', 'created_at']` | Recusado. Duplica um comportamento por omissão do DRF que a secção 4 já regista |
| `DefaultRouter` | Trocado por `SimpleRouter`. Criava uma rota-índice fora do contrato da secção 5 |
| `django.contrib.admin` | Retirado do `INSTALLED_APPS` e das urls. Mesma razão |
| `form.title` | Trocado por `form.elements.title`. Funciona, por uma particularidade do `HTMLFormElement`, mas lê-se como bug |
| `# ponytail:` em dois comentários | Trocado por `# Nota:`. Era jargão da ferramenta usada, não do projeto |
| `LANGUAGE_CODE = 'en-us'` | Trocado por `pt-pt`. Interface em português a devolver erros de validação em inglês |

Nenhuma destas saiu dos testes nem do revisor da F5. Saíram todas de ler o
código linha a linha. O que a revisão automática encontrou está em 5b.

O `@csrf_exempt` nunca chegou a ser proposto, e vale a pena registar porquê:
é a resposta habitual a um POST de `fetch` que devolve 403, e é uma regressão
de segurança apresentada como solução. A secção 6 fecha-a explicitamente. É o
exemplo mais claro de uma decisão que, se não estivesse escrita, teria sido
tomada pelo modelo.

## 5. Onde a IA errou

### a) O campo que não se limpava

O `form.reset()` ficou depois do `await` do POST. O campo só limpava quando a
resposta voltasse, e o que se escrevesse entretanto era concatenado ao título
anterior.

**Como se percebeu:** ao conduzir a interface na F4. Três tarefas criadas
seguidas produziram `Comprar café`, `Comprar caféRever o relatório` e
`Comprar caféRever o relatórioEntregar o repositório`. O log do servidor
confirmou, três POST com corpos de 88, 106 e 129 bytes, a crescer.

Os testes passavam antes e continuaram a passar. O defeito não vive na camada
que eles cobrem.

### b) Um comentário que descrevia código que não existia

No `refresh()`, se a mutação falhasse saltava-se para o `catch` e o redesenho
nunca corria — precisamente o caso que a secção 6 obriga a cobrir. O checkbox
ficava a mostrar um estado que o servidor não tinha.

O agravante estava no comentário escrito por cima da função: *"um erro repõe
sempre a UI no que está gravado"*. Descrevia a intenção, não o código. E a
reposição equivalente já existia no caminho do POST, o que mostra que a
necessidade era conhecida e não foi aplicada ao segundo sítio.

**Como se percebeu:** pelo revisor da F5. Não saiu dos testes nem de
auto-revisão — o mesmo modelo tinha lido aquela função e escrito o comentário
por cima dela.

A correção está aplicada e os 8 testes passam, mas não voltou a ser conduzida
no browser: a extensão desligou-se antes disso. Fica dito.

## 6. O que não foi delegado

O âmbito, e as decisões que o modelo tomaria sozinho.

A secção 8 do `ARQUITETURA.txt` existe porque cada linha dela é algo que um
modelo sugere de boa vontade se ninguém disser que não. Escrevê-la antes foi o
que permitiu recusar durante a construção sem reabrir a discussão de cada vez
— e foi o que tornou possível dar ao revisor da F5 uma lista fechada do que
não valia a pena propor.

O mesmo vale para as decisões da secção 3: foram tomadas por quem escreveu a
especificação, não por quem escreveu o código.
