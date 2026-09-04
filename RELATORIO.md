# Relatório de processo

O que a IA fez neste projeto, o que foi recusado, e onde errou.

Este documento é escrito parcialmente por IA.

A especificação que serviu de entrada é o [ARQUITETURA.txt](ARQUITETURA.txt),
escrito antes de existir código. Este relatório não a repete: quando a razão
de uma decisão já lá está, remete-se para a secção.

---

## 1. Ferramentas e modelos

| Ferramenta | Modelo | Onde |
|---|---|---|
| Claude Code (CLI) | Claude Opus 5 | F1 a F4, F6 — construção e escrita; fase 2 |
| Subagente de revisão | Claude Sonnet 5 | F5 — revisão independente |
| Extensão Chrome do Claude | — | F4 — condução da interface, nas duas passagens |

O revisor da F5 correu numa sessão separada. Recebeu o `ARQUITETURA.txt` e os
ficheiros, e nada do raciocínio de quem escreveu o código.

A F0 não entra na tabela porque não houve geração: `django-admin startproject`
e `startapp` produziram a estrutura, e o `config/settings.py` é o ficheiro
desse comando com três alterações na altura — dois apps acrescentados, o
`admin` retirado. O `LANGUAGE_CODE` mudou mais tarde, em revisão: ver
secção 4.

## 2. Método

O trabalho tem duas fases, e o histórico do repositório mostra-as como dois
commits.

### Fase 1 — construção e entrega

**Prompt inicial**, com o `ARQUITETURA.txt` completo por corpo:

> "Lê o ARQUITETURA.txt. Constrói o projeto que ele descreve, seguindo a
> sequência da secção 7 por ordem. (...)"

As oito fases F0 a F7 dessa secção correm todas dentro desta, por essa ordem,
e cada uma só avançou depois de o critério de pronto ser verificado.

**Correções, até ao commit 1:** três passagens, duas por prompt e uma à mão.
As duas instruções estão citadas por inteiro na secção 3.

| # | Via | Instrução dada, e o que rendeu |
|---|---|---|
| 1 | prompt | *"Abre no browser e usa a interface a sério: criar, marcar, remover, e forçar um erro do servidor."* — defeito 5a |
| 2 | manual | sem prompt: leitura do código gerado, linha a linha — as seis correções da secção 4 |
| 3 | prompt | *"Este projeto é deliberadamente mínimo. (...) Não inventes achados para parecer minucioso."*, em sessão limpa e com outro modelo — defeito 5b, e um teste em falta |

As vias não se substituem, e é esse o ponto de estarem enumeradas: nenhuma das
seis correções da passagem 2 saiu dos testes ou do revisor da passagem 3, e
nenhum dos dois defeitos saiu de reler código.

A enumeração em si é da fase 2, acrescentada a pedido explícito para a sequência
ficar legível sem se ter de a reconstruir a partir das secções 3 e 4. O que ela
enumera é da fase 1.

**Commit 1** fecha a fase 1: repositório publicado, com os três documentos.

### Fase 2 — revisão final

Correu depois da F7, com o repositório já publicado. Não estava prevista na
secção 7 do ARQUITETURA.txt.

**Prompt único**, citado por inteiro na secção 3:

> "Este repositório está entregue e publicado, num commit único. (...) A alínea
> 5b do relatório diz que esta condução ficou por fazer depois da correção que
> ela descreve é essa que estás a repetir, por isso trata o que aparecer como
> defeito novo, não como confirmação. (...) Não inventes. Se não tiveres
> registo de alguma coisa, diz que não tens, em vez de deduzir."


**Commit 2** fecha a fase 2.

### O que os critérios de pronto renderam

| Critério de pronto | Travou? |
|---|---|
| F2 — todos os testes falham pelo motivo certo | não |
| F3 — F2 passa | não: passou à primeira |
| F4 — CRUD completo verificado no browser | **sim, nas duas conduções** |
| F5 — o segundo modelo não encontra problemas válidos | **sim, uma vez** |

A segunda condução da F4 é a da fase 2. Os três defeitos da secção 5 são
exatamente esses bloqueios. Nenhum foi encontrado a reler código.

## 3. Prompts

Os três que se seguem são da fase 1, citados por inteiro. O que foi pedido na
fase 2 está resumido na secção 2.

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

### F5 — revisão pré apresentação

> Este repositório está entregue e publicado, num commit único. Vai haver um
> segundo commit antes de eu apresentar o projeto, e é o último.

> Primeiro verifica o estado do que está entregue, sem alterar nada: corre a
> suite, o manage.py check e o makemigrations --check; confirma que o working
> tree está limpo e sincronizado com o remoto e que o repositório está mesmo
> público; e confirma no código as afirmações que o RELATORIO.md faz sobre ele,
> em particular a que diz que o config/settings.py é o ficheiro do startproject
> com três alterações.

> Depois conduz a interface no browser, a sério: criar várias tarefas seguidas,
> marcar, remover, e forçar um erro do servidor apagando uma tarefa por fora e
> clicando na linha dela. Os testes cobrem a API, não o DOM. A alínea 5b do
> relatório diz que esta condução ficou por fazer depois da correção que ela
> descreve é essa que estás a repetir, por isso trata o que aparecer como
> defeito novo, não como confirmação. Corrige o que encontrares e volta a
> conduzir para confirmar.

> Depois atualiza o RELATORIO.md, e só ele. O ARQUITETURA.txt não se toca: é o
> prompt inicial, e a validade dele vem de ter sido escrito antes do código. O
> README só muda se disser algo que deixou de ser verdade.

> No RELATORIO.md: acrescenta à secção 5 o que esta sessão encontrar, com a forma
> como foi detetado; reescreve a secção 2 em duas fases, uma por commit, sendo a
> fase 1 do prompt inicial ao commit 1 e a fase 2 esta sessão; na fase 1 enumera
> as passagens de correção que houve antes do commit 1, dizendo em cada uma se
> foi por prompt ou à mão; e escreve os prompts na linguagem em que foram dados,
> de mim para ti, citando verbatim os que tiveres no registo.

> Não inventes. Se não tiveres registo de alguma coisa — a ordem das passagens da
> fase 1, por exemplo — diz que não tens, em vez de deduzir. Não me proponhas
> alterações ao âmbito da secção 8. Não faças commit nem push sem eu dizer.

**Resultado:** o defeito 5c, e a reescrita desta secção.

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

A correção está aplicada e os 8 testes passam. Ficou por conduzir no browser —
a extensão desligou-se antes disso — e foi ao fazer essa passagem, já na fase 2,
que apareceu a alínea c).

### c) Uma mensagem em inglês numa interface em português

O `readableError()` devolvia ao utilizador o primeiro valor do JSON de erro,
fosse ele qual fosse. Num erro de validação isso é o texto certo e já vem
traduzido — *"Este campo não pode ser em branco."*. Num 404 é o campo `detail`
do Django REST Framework, que não é traduzido: a página mostrava *"No Task
matches the given query."*.

**Como se percebeu:** ao conduzir no browser a verificação que a alínea b)
tinha deixado por fazer. Apagou-se uma tarefa por fora da interface e clicou-se
na checkbox dessa linha. O redesenho corrigiu a lista, como a correção de b)
obriga — e ficou por baixo dele a mensagem em inglês.

Os testes não o apanhavam pela mesma razão de a): cobrem a API, e a API estava
certa. O 404 e o seu corpo são o comportamento esperado. O defeito estava em
quem o traduzia para a interface.

**Correção:** `detail` é excluído do que chega ao utilizador e sobra a mensagem
genérica. Os erros por campo continuam a passar tal como estavam.

## 6. O que não foi delegado

O âmbito, e as decisões que o modelo tomaria sozinho.

A secção 8 do `ARQUITETURA.txt` existe porque cada linha dela é algo que um
modelo sugere de boa vontade se ninguém disser que não. Escrevê-la antes foi o
que permitiu recusar durante a construção sem reabrir a discussão de cada vez
— e foi o que tornou possível dar ao revisor da F5 uma lista fechada do que
não valia a pena propor.

O mesmo vale para as decisões da secção 3: foram tomadas por quem escreveu a
especificação, não por quem escreveu o código.
