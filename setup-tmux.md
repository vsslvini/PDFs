# Tutorial: Configurando e Estilizando o Tmux (visual arredondado + cores)

Guia completo para instalar, estruturar de forma modular e estilizar o tmux no Ubuntu, com status bar arredondada, cores vivas e plugins essenciais.

---

## Índice

1. [Instalação](#1-instalação)
2. [Estrutura modular de configuração](#2-estrutura-modular-de-configuração)
3. [Configurações essenciais](#3-configurações-essenciais)
4. [Gerenciador de plugins: TPM](#4-gerenciador-de-plugins-tpm)
5. [Visual arredondado com Catppuccin](#5-visual-arredondado-com-catppuccin)
6. [Alternativa: status bar 100% manual (powerline arredondado)](#6-alternativa-status-bar-100-manual-powerline-arredondado)
7. [Integração com terminal transparente](#7-integração-com-terminal-transparente)
8. [Atalhos finais e dicas](#8-atalhos-finais-e-dicas)

---

## 1. Instalação

```bash
sudo apt update
sudo apt install tmux -y
tmux -V   # confirma a versão instalada
```

Recomenda-se tmux **3.2+** para suporte completo a estilização de status bar. Se a versão do `apt` estiver desatualizada, dá pra compilar da fonte ou usar um PPA — mas geralmente a versão do repositório já atende.

---

## 2. Estrutura modular de configuração

Em vez de um `.tmux.conf` gigante, vamos separar por responsabilidade dentro de `~/.config/tmux/`:

```
~/.config/tmux/
├── tmux.conf          # arquivo raiz — só source-file
├── keybinds.conf       # atalhos
├── general.conf        # comportamento geral (mouse, index, etc.)
├── theme.conf           # cores e status bar
└── plugins.conf          # lista de plugins (TPM)
```

Crie a estrutura:

```bash
mkdir -p ~/.config/tmux
touch ~/.config/tmux/{tmux.conf,keybinds.conf,general.conf,theme.conf,plugins.conf}
```

A partir do tmux 3.1, o `~/.config/tmux/tmux.conf` já é reconhecido nativamente. Para garantir compatibilidade com versões mais antigas, crie também o symlink:

```bash
ln -sf ~/.config/tmux/tmux.conf ~/.tmux.conf
```

No arquivo raiz **`~/.config/tmux/tmux.conf`**:

```tmux
source-file ~/.config/tmux/general.conf
source-file ~/.config/tmux/keybinds.conf
source-file ~/.config/tmux/theme.conf
source-file ~/.config/tmux/plugins.conf
```

---

## 3. Configurações essenciais

Em **`general.conf`**:

```tmux
# Terminal com suporte a 256 cores / true color (essencial pro visual ficar bonito)
set -g default-terminal "tmux-256color"
set -ag terminal-overrides ",xterm-256color:RGB"

# Mouse habilitado (scroll, resize de painel, seleção)
set -g mouse on

# Índices começando em 1 (mais intuitivo)
set -g base-index 1
setw -g pane-base-index 1

# Renumerar janelas automaticamente ao fechar uma
set -g renumber-windows on

# Histórico de scroll maior
set -g history-limit 10000

# Reduzir delay do ESC (importante se usar vim/neovim dentro do tmux)
set -sg escape-time 0

# Focus events (pro Neovim detectar foco corretamente)
set -g focus-events on
```

Em **`keybinds.conf`**:

```tmux
# Prefixo mais ergonômico
unbind C-b
set -g prefix C-a
bind C-a send-prefix

# Reload rápido da config
bind r source-file ~/.config/tmux/tmux.conf \; display "Config recarregada!"

# Split de painéis mais intuitivo (mantendo o diretório atual)
unbind '"'
unbind %
bind | split-window -h -c "#{pane_current_path}"
bind - split-window -v -c "#{pane_current_path}"

# Novas janelas também mantêm o diretório atual
bind c new-window -c "#{pane_current_path}"

# Navegação entre painéis estilo Vim
bind h select-pane -L
bind j select-pane -D
bind k select-pane -U
bind l select-pane -R

# Redimensionar painéis com Shift + Vim keys
bind -r H resize-pane -L 5
bind -r J resize-pane -D 5
bind -r K resize-pane -U 5
bind -r L resize-pane -R 5
```

---

## 4. Gerenciador de plugins: TPM

```bash
git clone https://github.com/tmux-plugins/tpm ~/.config/tmux/plugins/tpm
```

Em **`plugins.conf`**:

```tmux
set -g @plugin 'tmux-plugins/tpm'
set -g @plugin 'tmux-plugins/tmux-sensible'
set -g @plugin 'tmux-plugins/tmux-resurrect'
set -g @plugin 'tmux-plugins/tmux-continuum'
set -g @plugin 'catppuccin/tmux'

# Inicializa o TPM — deve ser SEMPRE a última linha do arquivo
run '~/.config/tmux/plugins/tpm/tpm'
```

| Plugin | Função |
|---|---|
| `tmux-sensible` | conjunto de configs padrão sensatas |
| `tmux-resurrect` | salva/restaura sessões inteiras (sobrevive a reboot) |
| `tmux-continuum` | auto-save contínuo, integra com o resurrect |
| `catppuccin/tmux` | tema visual completo com bordas arredondadas e cores |

Para instalar: abra o tmux e pressione `prefix + I` (ou seja, `Ctrl+A` depois `Shift+I`) — ele baixa e ativa tudo que está listado.

---

## 5. Visual arredondado com Catppuccin

O tema **Catppuccin** é o que dá o efeito arredondado (separadores em formato de "pílula") e uma paleta pastel bem popular.

Em **`theme.conf`**:

```tmux
# --- Catppuccin (flavour: mocha / macchiato / frappe / latte) ---
set -g @catppuccin_flavour 'mocha'

# Formato arredondado dos separadores de janela
set -g @catppuccin_window_left_separator ""
set -g @catppuccin_window_right_separator " "
set -g @catppuccin_window_middle_separator " █"
set -g @catppuccin_window_number_position "right"

set -g @catppuccin_window_default_fill "number"
set -g @catppuccin_window_default_text "#W"

set -g @catppuccin_window_current_fill "number"
set -g @catppuccin_window_current_text "#W"

# Módulos exibidos na barra
set -g @catppuccin_status_modules_right "directory session date_time"
set -g @catppuccin_status_left_separator  ""
set -g @catppuccin_status_right_separator ""
set -g @catppuccin_status_fill "icon"
set -g @catppuccin_status_connect_separator "no"

set -g @catppuccin_directory_text "#{pane_current_path}"
set -g @catppuccin_date_time_text "%H:%M"

# Posição da status bar
set -g status-position bottom
set -g status-interval 5
```

> Os glifos `""`, `""`, `""`, `"█"` são caracteres **Powerline/Nerd Font** — sem uma Nerd Font instalada e selecionada no seu terminal, eles aparecem como quadrados. Se ainda não configurou, veja a seção 7 do outro guia (setup-shell-ubuntu.md) sobre instalação de Nerd Fonts.

Depois de editar, recarregue com `prefix + r` (ou `Ctrl+A` → `r`, conforme o keybind definido acima).

---

## 6. Alternativa: status bar 100% manual (powerline arredondado)

Se preferir não depender de um plugin de tema (mais controle, menos "mágica"), dá pra montar o efeito arredondado na mão. Substitua o conteúdo de `theme.conf` por algo assim:

```tmux
# Paleta (estilo Catppuccin Mocha)
set -g @bg      "#1e1e2e"
set -g @surface "#313244"
set -g @mauve   "#cba6f7"
set -g @blue    "#89b4fa"
set -g @green   "#a6e3a1"
set -g @yellow  "#f9e2af"
set -g @text    "#cdd6f4"

set -g status-style "bg=#{@bg},fg=#{@text}"

# Painel ativo com borda colorida
set -g pane-border-style "fg=#{@surface}"
set -g pane-active-border-style "fg=#{@mauve}"

# Janela ativa vs inativa, com "pílulas" arredondadas via glifos Nerd Font
set -g window-status-current-format "#[fg=#{@bg},bg=#{@mauve}] #I #[fg=#{@text},bg=#{@surface}] #W #[fg=#{@surface},bg=#{@bg}]"
set -g window-status-format "#[fg=#{@bg},bg=#{@surface}] #I #[fg=#{@text}] #W "

# Status esquerda: sessão em destaque
set -g status-left "#[fg=#{@bg},bg=#{@green},bold] 󰙀 #S #[fg=#{@green},bg=#{@bg}]"
set -g status-left-length 30

# Status direita: diretório + hora, em "pílula"
set -g status-right "#[fg=#{@surface},bg=#{@bg}]#[fg=#{@text},bg=#{@surface}] 󰉋 #{b:pane_current_path} #[fg=#{@blue},bg=#{@surface}]#[fg=#{@bg},bg=#{@blue},bold]  %H:%M "
set -g status-right-length 60
```

Os caracteres ``, ``, `` funcionam como "meias-pílulas" que dão o efeito arredondado — mudando a cor de fundo entre o glifo e o próximo bloco. Ajuste as cores hex pra qualquer paleta (Nord, Gruvbox, Tokyo Night, Dracula) trocando só os valores de `@bg`, `@surface`, `@mauve`, etc.

---

## 7. Integração com terminal transparente

Se seu terminal (Kitty, por exemplo) estiver com `background_opacity` configurado, force o tmux a **não** pintar fundo sólido, senão ele quebra a transparência dentro dos painéis:

```tmux
set -g status-bg default
set -g status-style "bg=default"
set -ga window-style "bg=default"
set -ga window-active-style "bg=default"
```

> Atenção: isso pode conflitar com as cores de fundo definidas no tema Catppuccin da seção 5. Use uma abordagem ou outra — combine com fundo sólido (mais legível) OU transparência total (mais integrado ao terminal), não os dois ao mesmo tempo.

---

## 8. Atalhos finais e dicas

| Atalho | Ação |
|---|---|
| `Ctrl+A` + `\|` | split vertical |
| `Ctrl+A` + `-` | split horizontal |
| `Ctrl+A` + `h/j/k/l` | navegar entre painéis (estilo Vim) |
| `Ctrl+A` + `Shift+h/j/k/l` | redimensionar painel |
| `Ctrl+A` + `r` | recarregar config |
| `Ctrl+A` + `I` | instalar/atualizar plugins (TPM) |
| `Ctrl+A` + `c` | nova janela |
| `Ctrl+A` + `d` | desanexar sessão (fica rodando em background) |
| `tmux attach` | reanexar à última sessão |

### Testar tudo de uma vez

```bash
tmux kill-server   # mata sessões antigas pra testar do zero
tmux
```

Se algum ícone não aparecer, o problema quase sempre é a fonte do terminal — confirme que uma Nerd Font está selecionada antes de mexer mais na config do tmux.
