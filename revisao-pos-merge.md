# Revisão pós-merge: código morto e aderência ao padrão

Instruções para o assistente de código. Leia tudo antes de alterar qualquer
arquivo.

## Contexto

Este repositório acabou de passar por um merge com muitos conflitos
resolvidos manualmente. É provável que exista resíduo dessa resolução:
blocos duplicados, trechos órfãos, imports repetidos, código que ficou sem
uso. Também é possível que partes não sigam a convenção do projeto.

O objetivo é diagnosticar isso e corrigir com cuidado, sem mudar
comportamento.

Há um teste falhando neste momento, na parte de validação de UI, e a causa
ainda não foi identificada. Isso muda a ordem do trabalho (ver a seção
"Situação atual" abaixo).

## Escopo

A prioridade é o código que veio da branch de validação de UI. O código que
veio da branch da task já passou por revisão do time e é presumido
conforme, então não é alvo de padronização.

Ordem de atenção:

1. Arquivos da validação de UI (leitura da árvore de acessibilidade,
   seletores, asserções, captura de evidência)
2. Pontos onde a validação de UI encosta no resto do teste (a sequência do
   teste, a leitura do contador, o formato de saída para o validador)
3. Todo o resto

Sobre o item 3: presumido conforme não é verificado. Se você encontrar
resíduo de merge (bloco duplicado, função redefinida, marcador esquecido)
em arquivo que veio da branch da task, relate mesmo assim, porque resíduo
não é questão de padrão, é defeito introduzido pelo merge. O que não se faz
ali é padronização de estilo.

Para saber o que veio de onde, use o histórico em vez de adivinhar:

```
git log --oneline --graph -20
git diff <branch-da-task>...HEAD --stat
```

## Regra de ouro

O padrão deste projeto é o que está no próprio repositório, não o que é
considerado boa prática em geral. Antes de apontar qualquer desvio, leia
pelo menos cinco arquivos já existentes e estáveis (de preferência os que
não foram tocados pelo merge) e derive a convenção deles.

Se houver arquivo de configuração de estilo (`.editorconfig`, `setup.cfg`,
`pyproject.toml`, `.pylintrc`, `.flake8`, `CONTRIBUTING.md`), ele tem
precedência sobre qualquer inferência sua.

Quando o repositório for inconsistente entre si, relate a inconsistência em
vez de escolher um lado sozinho.

## Fase 1: diagnóstico, sem alterar nada

Nesta fase você não modifica arquivo nenhum. Só produz o relatório descrito
no final.

### 1.1 Resíduo de conflito

Procure e liste:

- Marcadores esquecidos (`<<<<<<<`, `=======`, `>>>>>>>`)
- Blocos de código duplicados literalmente, ou quase, dentro do mesmo
  arquivo
- Imports repetidos ou não utilizados
- Funções definidas duas vezes com o mesmo nome (a segunda silenciosamente
  sobrescreve a primeira em Python)
- Trechos claramente incoerentes, como uma variável atribuída duas vezes
  seguidas com valores diferentes

Esta é a categoria mais provável de problema real. Priorize-a.

### 1.2 Código morto

Não classifique nada como morto sem evidência. Para cada candidato,
apresente:

- O símbolo (função, classe, constante, variável)
- Onde ele é definido
- O resultado da busca pelo nome dele em todo o repositório

Um símbolo só é morto se não aparece em lugar nenhum além da própria
definição. Antes de concluir, verifique também:

- Uso por nome em string (`getattr`, importação dinâmica, configuração)
- Referência em arquivo que não é código (YAML, JSON, script de shell,
  `.bat`)
- Se é ponto de entrada chamado de fora do repositório
- Se faz parte de API pública consumida por outro projeto
- Se está exportado em `__init__.py` ou equivalente

Na dúvida, classifique como incerto e explique a dúvida. Incerto não vira
remoção.

### 1.3 Aderência ao padrão

Compare o código tocado pelo merge com a convenção que você derivou.
Verifique, entre outros:

- Nomenclatura (arquivos, funções, variáveis, constantes)
- Organização e ordem de imports
- Tratamento de erro (o projeto usa exceção, código de retorno, log?)
- Formato das mensagens de log e de saída
- Estrutura de docstring e comentário
- Tamanho e indentação de linha

Para cada desvio, cite o arquivo de referência que estabelece a convenção.
Apontamento sem referência não entra no relatório.

## Situação atual: teste falhando

A validação de UI está com erro depois do merge. Enquanto isso não for
resolvido, nada de limpeza.

O motivo é prático. Com o teste vermelho, não existe referência para dizer
se uma alteração sua quebrou algo, porque já está quebrado. Toda correção
vira chute.

A ordem correta é: descobrir a causa do erro, corrigir, teste passando, e só
então limpar.

O diagnóstico da fase 1 ajuda aqui, e por isso pode ser feito agora. Falha
que aparece logo depois de um merge costuma vir justamente do item 1.1
(função redefinida, bloco duplicado, import sobrescrito, trecho de uma das
versões que ficou pela metade). Comece por ali, no arquivo que o traceback
apontar.

Compare a versão atual do arquivo com as duas de origem antes de supor
qualquer coisa:

```
git log --oneline --graph -20
git diff HEAD~1 -- <arquivo-do-erro>
```

## Fase 2: correção

Só comece depois que o teste voltar a passar e que o relatório da fase 1 for
revisado por uma pessoa.

Trabalhe em etapas separadas, nesta ordem, e pare para confirmação entre
elas:

1. Resíduo de conflito (o que é claramente lixo de merge)
2. Código morto confirmado, um símbolo por vez
3. Aderência ao padrão, um tipo de desvio por vez

Cada etapa deve resultar em um commit próprio, com mensagem que diga o que
foi feito e por quê. Não misture as três num commit só, porque isso impede
reverter uma sem perder as outras.

## Limites

Não faça, em nenhuma hipótese, sem pedir antes:

- Mudar comportamento observável do código
- Renomear função, classe ou constante usada fora do arquivo
- Reformatar arquivo inteiro que não foi tocado pelo merge (isso polui o
  diff e esconde as mudanças que importam)
- Alterar teste para fazê-lo passar
- Remover tratamento de erro, log ou validação por parecerem redundantes
- Mexer em arquivo de configuração de build, CI ou dependência
- Alterar código de outra pessoa que veio pelo merge sem sinalizar
  explicitamente no relatório

Se uma correção parecer necessária mas cair em algum item desta lista,
descreva no relatório em vez de executar.

## Formato do relatório

Agrupe por categoria (resíduo, morto, padrão) e, dentro de cada uma, por
arquivo. Para cada item:

- Arquivo e linha
- O que foi encontrado
- A evidência (resultado de busca, arquivo de referência)
- Correção sugerida
- Nível de confiança: alto, médio, ou incerto

Ordene por confiança, do mais certo para o mais duvidoso. Termine com uma
contagem por categoria e por nível de confiança.

## Verificação humana

Depois de cada etapa da fase 2, a pessoa responsável vai rodar:

```
git diff
```

e a suíte de testes. Uma alteração que não passe nos dois é revertida
inteira, então prefira mudanças pequenas e isoladas a uma limpeza grande de
uma vez.
