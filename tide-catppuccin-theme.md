# Passo a Passo: Aplicando a Paleta Catppuccin Mocha no Tide (Fish)

Guia para deixar o prompt do Fish (via Tide) combinando com a mesma paleta já usada no tmux (Catppuccin Mocha).

---

## Índice

1. [Onde colocar a configuração](#1-onde-colocar-a-configuração)
2. [Criar o arquivo de tema](#2-criar-o-arquivo-de-tema)
3. [Conteúdo do arquivo](#3-conteúdo-do-arquivo)
4. [Aplicar e testar](#4-aplicar-e-testar)
5. [Referência rápida da paleta](#5-referência-rápida-da-paleta)
6. [Reverter, se precisar](#6-reverter-se-precisar)

---

## 1. Onde colocar a configuração

As variáveis do Tide (`tide_*`) são **variáveis universais** do fish (`set -U`) — isso significa que, tecnicamente, elas já persistem sozinhas depois de definidas uma vez, gravadas em `~/.config/fish/fish_variables`.

Só que digitar tudo direto no terminal tem dois problemas: não fica documentado, e não é versionável no seu repositório. Por isso, a prática recomendada (e o padrão da sua estrutura modular) é colocar essas definições dentro de um arquivo próprio em `conf.d/`:

```
~/.config/fish/conf.d/zz-theme.fish
```

O prefixo `zz-` é proposital: os arquivos em `conf.d/` carregam em ordem alfabética, e queremos que **esse arquivo carregue depois do Tide**, garantindo que nossas cores não sejam sobrescritas por nenhum valor padrão do plugin.

---

## 2. Criar o arquivo de tema

```bash
touch ~/.config/fish/conf.d/zz-theme.fish
```

Abra pra editar (use seu editor de preferência — aqui um exemplo com nano):

```bash
nano ~/.config/fish/conf.d/zz-theme.fish
```

---

## 3. Conteúdo do arquivo

Cole o seguinte dentro de `zz-theme.fish`:

```fish
# ============================================
# Tema Catppuccin Mocha — combinando com tmux
# ============================================

# --- Diretório (prompt de path) ---
set -U tide_pwd_color_dirs cba6f7             # mauve
set -U tide_pwd_color_anchors cba6f7
set -U tide_pwd_color_truncated_dirs 6c7086   # cinza apagado

# --- Git ---
set -U tide_git_color_branch cba6f7           # mauve
set -U tide_git_color_operation f38ba8        # red
set -U tide_git_color_dirty f9e2af            # yellow
set -U tide_git_color_staged a6e3a1           # green
set -U tide_git_color_untracked 89b4fa        # blue
set -U tide_git_color_conflicted f38ba8       # red

# --- Contexto (usuário@host) ---
set -U tide_context_color_default cba6f7      # mauve
set -U tide_context_color_root f38ba8         # red

# --- Status do último comando ---
set -U tide_status_color a6e3a1               # green (sucesso)
set -U tide_status_color_failure f38ba8       # red (erro)

# --- Moldura / linha de conexão do prompt ---
set -U tide_prompt_color_frame_and_connection 6c7086

# --- Hora (se o módulo estiver ativo) ---
set -U tide_time_color 6c7086
```

Salve e feche (no nano: `Ctrl+O`, `Enter`, `Ctrl+X`).

---

## 4. Aplicar e testar

Como são variáveis universais (`-U`), elas aplicam **imediatamente**, sem precisar reiniciar o shell — mas para confirmar que tudo carregou corretamente a partir do arquivo (e não só da sessão atual), feche e abra um terminal novo:

```fish
exit
```

Depois abra o Kitty de novo e confirme visualmente. Se quiser confirmar via comando que as variáveis estão de fato gravadas:

```fish
set -U | grep tide_pwd_color_dirs
```

Deve retornar `cba6f7`.

---

## 5. Referência rápida da paleta

Paleta Catppuccin Mocha, mesma usada no `theme.conf` do tmux:

| Cor | Hex | Uso sugerido |
|---|---|---|
| Mauve | `cba6f7` | destaque principal (diretório, branch git, contexto) |
| Green | `a6e3a1` | sucesso, staged |
| Red | `f38ba8` | erro, conflito, root |
| Yellow | `f9e2af` | dirty / modificado |
| Blue | `89b4fa` | untracked, info |
| Surface (cinza) | `6c7086` | elementos secundários, moldura, hora |

Para trocar qualquer cor, basta substituir o valor hex (sem `#`) na linha correspondente do `zz-theme.fish` e abrir um terminal novo.

---

## 6. Reverter, se precisar

Como são variáveis universais, apagar o arquivo **não** limpa o que já foi aplicado — as variáveis continuam salvas em `fish_variables` até serem explicitamente removidas. Para reverter tudo:

```fish
set -e tide_pwd_color_dirs
set -e tide_pwd_color_anchors
set -e tide_pwd_color_truncated_dirs
set -e tide_git_color_branch
set -e tide_git_color_operation
set -e tide_git_color_dirty
set -e tide_git_color_staged
set -e tide_git_color_untracked
set -e tide_git_color_conflicted
set -e tide_context_color_default
set -e tide_context_color_root
set -e tide_status_color
set -e tide_status_color_failure
set -e tide_prompt_color_frame_and_connection
set -e tide_time_color
```

E remova o arquivo:
```bash
rm ~/.config/fish/conf.d/zz-theme.fish
```
