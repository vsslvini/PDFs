# Guia: Personalizando as Cores dos Segmentos (Rainbow) no Tide

Quando o Tide está no modo **Rainbow**, cada parte do prompt (diretório, git, contexto, status) vira uma "cápsula" com fundo colorido — é isso que dá aquele contorno arredondado ao redor do ícone/texto. Este guia explica como trocar essas cores pela sua própria paleta.

---

## Índice

1. [Por que o `tide configure` já veio com azul/verde](#1-por-que-o-tide-configure-já-veio-com-azulverde)
2. [Descobrir os nomes reais das variáveis](#2-descobrir-os-nomes-reais-das-variáveis)
3. [Diferença entre modo Lean e Rainbow](#3-diferença-entre-modo-lean-e-rainbow)
4. [Aplicando sua paleta nos segmentos](#4-aplicando-sua-paleta-nos-segmentos)
5. [Onde salvar (arquivo modular)](#5-onde-salvar-arquivo-modular)
6. [Separadores arredondados (as "pontas" da cápsula)](#6-separadores-arredondados-as-pontas-da-cápsula)
7. [Testar e resolver conflitos](#7-testar-e-resolver-conflitos)

---

## 1. Por que o `tide configure` já veio com azul/verde

O wizard do `tide configure` não pergunta cor — ao escolher o estilo **Rainbow**, ele aplica um preset de cores próprio (esse azul/verde padrão) direto nas variáveis universais do fish. Isso sobrescreve qualquer customização anterior, inclusive a que fizemos manualmente antes.

---

## 2. Descobrir os nomes reais das variáveis

O modo Rainbow usa (ou reaproveita, com efeito diferente) as variáveis `tide_*_color_*`. Para ver exatamente quais existem na sua instalação agora — já com os valores que o wizard aplicou — rode:

```fish
set -U | grep -i tide_ | grep -i color
```

Isso lista todas as variáveis relacionadas a cor que o Tide está usando atualmente. Guarde essa lista — é nela que vamos mexer.

---

## 3. Diferença entre modo Lean e Rainbow

| | **Lean** (modo texto) | **Rainbow** (modo cápsula) |
|---|---|---|
| O que a variável de cor controla | Só a cor do texto/ícone | O **fundo** do segmento inteiro |
| Contraste do texto | Fixo (você define) | Calculado automaticamente pelo Tide, com base no fundo |
| Visual | Sem "contorno" | Cápsula arredondada colorida |

Ou seja: se você já tinha configurado `tide_pwd_color_dirs cba6f7` no modo Lean, essa mesma variável, no modo Rainbow, agora pinta o **fundo** da cápsula do diretório de mauve — não precisa mudar o nome da variável, só entender que o efeito visual dela mudou.

---

## 4. Aplicando sua paleta nos segmentos

Variáveis mais comuns que controlam o fundo de cada cápsula (nomes podem variar levemente conforme a versão do Tide — confirme com o comando do passo 2):

```fish
# Diretório
set -U tide_pwd_color_dirs cba6f7           # mauve

# Git
set -U tide_git_color_branch cba6f7         # mauve
set -U tide_git_color_operation f38ba8      # red
set -U tide_git_color_dirty f9e2af          # yellow
set -U tide_git_color_staged a6e3a1         # green
set -U tide_git_color_untracked 89b4fa      # blue
set -U tide_git_color_conflicted f38ba8     # red

# Contexto (usuário@host)
set -U tide_context_color_default cba6f7    # mauve
set -U tide_context_color_root f38ba8       # red

# Status do último comando
set -U tide_status_color a6e3a1             # green (sucesso)
set -U tide_status_color_failure f38ba8     # red (erro)

# Sistema operacional (se o módulo estiver ativo)
set -U tide_os_color cba6f7

# Hora
set -U tide_time_color 6c7086
```

> Se o `set -U | grep tide_ | grep color` do passo 2 mostrar variáveis com nomes diferentes desses (ex: algo com `_bg_` no nome, específico de versões mais novas do Rainbow), use os nomes exatos que apareceram na sua lista — o princípio é o mesmo, só muda o nome.

---

## 5. Onde salvar (arquivo modular)

Mesmo esquema de antes: como são variáveis universais, você pode digitar direto no terminal, mas o ideal é manter documentado e versionável.

```bash
nano ~/.config/fish/conf.d/zz-theme.fish
```

Cole as linhas do passo 4 dentro desse arquivo (substituindo o conteúdo antigo, se já existia). O prefixo `zz-` garante que ele carregue **depois** do script do Tide, então suas cores vencem por último — inclusive depois de rodar `tide configure` de novo no futuro.

---

## 6. Separadores arredondados (as "pontas" da cápsula)

O contorno arredondado em si (o efeito de "pílula") vem de glifos específicos nas pontas de cada segmento, controlados por estas variáveis:

```fish
set -U tide_left_prompt_prefix ''
set -U tide_left_prompt_suffix ''
set -U tide_right_prompt_prefix ''
set -U tide_right_prompt_suffix ''
set -U tide_left_prompt_separator_same_color ''
set -U tide_left_prompt_separator_diff_color ''
set -U tide_right_prompt_separator_same_color ''
set -U tide_right_prompt_separator_diff_color ''
```

Adicione essas linhas junto no mesmo `zz-theme.fish`. Sem uma **Nerd Font** selecionada no terminal, esses glifos aparecem quebrados/quadrados em vez de arredondados — confirme a fonte no `font.conf` do Kitty antes de desconfiar da config.

---

## 7. Testar e resolver conflitos

Depois de salvar o arquivo, force o recarregamento:

```fish
source ~/.config/fish/conf.d/zz-theme.fish
```

Ou feche e abra um terminal novo para testar do zero.

**Se alguma cor não mudar:** provavelmente existe uma variável do Rainbow com nome diferente do que está no seu arquivo (versões novas do Tide adicionam variáveis específicas de fundo). Rode de novo:

```fish
set -U | grep -i tide_ | grep -i color
```

Compare a lista com o que está no seu `zz-theme.fish` — qualquer variável que apareça na lista e não esteja no seu arquivo é uma que o `tide configure` ainda está controlando sozinha.

**Se rodar `tide configure` de novo no futuro:** ele volta a sobrescrever tudo. Depois de rodar o wizard, sempre rode `source ~/.config/fish/conf.d/zz-theme.fish` de novo (ou abra um terminal novo) para sua paleta reassumir.
