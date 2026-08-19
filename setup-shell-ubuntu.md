# Setup Modular: Kitty + Fish + Zsh no Ubuntu

Guia para configurar um ambiente de terminal modular no Ubuntu, com o Kitty como emulador padrão e Fish/Zsh como shells, usando `~/.config` como base para tudo.

---

## Índice

1. [Instalar o Kitty](#1-instalar-o-kitty)
2. [Definir o Kitty como emulador padrão do Ubuntu](#2-definir-o-kitty-como-emulador-padrão-do-ubuntu)
3. [Configuração modular do Kitty](#3-configuração-modular-do-kitty)
4. [Instalar Fish e Zsh](#4-instalar-fish-e-zsh)
5. [Fish modular](#5-fish-modular)
6. [Zsh modular](#6-zsh-modular)
7. [Personalizando o Kitty (transparência e visual)](#7-personalizando-o-kitty-transparência-e-visual)
8. [Alternando entre Fish e Zsh](#8-alternando-entre-fish-e-zsh)

---

## 1. Instalar o Kitty

```bash
sudo apt update
curl -L https://sw.kovidgoyal.net/kitty/installer.sh | sh /dev/stdin
```

Isso instala em `~/.local/kitty.app`. Depois, crie os links simbólicos e os atalhos de desktop:

```bash
mkdir -p ~/.local/bin
ln -sf ~/.local/kitty.app/bin/kitty ~/.local/bin/kitty
ln -sf ~/.local/kitty.app/bin/kitten ~/.local/bin/kitten

cp ~/.local/kitty.app/share/applications/kitty.desktop ~/.local/share/applications/
cp ~/.local/kitty.app/share/applications/kitty-open.desktop ~/.local/share/applications/

sed -i "s|Icon=kitty|Icon=$(readlink -f ~)/.local/kitty.app/share/icons/hicolor/256x256/apps/kitty.png|g" ~/.local/share/applications/kitty*.desktop
sed -i "s|Exec=kitty|Exec=$(readlink -f ~)/.local/kitty.app/bin/kitty|g" ~/.local/share/applications/kitty*.desktop
```

Confirme que `~/.local/bin` está no `PATH` (normalmente já está em distros recentes do Ubuntu).

---

## 2. Definir o Kitty como emulador padrão do Ubuntu

```bash
sudo update-alternatives --install /usr/bin/x-terminal-emulator x-terminal-emulator ~/.local/kitty.app/bin/kitty 50
sudo update-alternatives --config x-terminal-emulator
```

Escolha o Kitty na lista apresentada.

No GNOME, o atalho `Ctrl+Alt+T` costuma estar vinculado ao `gnome-terminal`. Para trocar:

> `Configurações` → `Teclado` → `Atalhos de Teclado` → editar o atalho e apontar o comando para `kitty`.

---

## 3. Configuração modular do Kitty

O Kitty lê `~/.config/kitty/kitty.conf` nativamente e suporta a diretiva `include`, o que permite dividir a config em módulos.

Estrutura sugerida:

```
~/.config/kitty/
├── kitty.conf          # arquivo raiz, só contém includes
├── theme.conf
├── font.conf
├── keybinds.conf
└── window.conf
```

**`kitty.conf`:**
```ini
include theme.conf
include font.conf
include keybinds.conf
include window.conf
```

Cada arquivo cuida de uma responsabilidade só (tema, fonte, atalhos, layout de janela), facilitando manutenção e versionamento independente.

---

## 4. Instalar Fish e Zsh

```bash
sudo apt install fish zsh
```

Para trocar o shell padrão do usuário:

```bash
chsh -s $(which fish)   # ou $(which zsh)
```

> É necessário deslogar e logar novamente (ou reiniciar) para o efeito valer em todos os terminais.

---

## 5. Fish modular

O Fish já é modular por padrão: todo arquivo `.fish` dentro de `~/.config/fish/conf.d/` é carregado automaticamente, em ordem alfabética, antes do `config.fish`.

Estrutura sugerida:

```
~/.config/fish/
├── config.fish
├── conf.d/
│   ├── 00-env.fish
│   ├── 10-aliases.fish
│   └── 20-abbr.fish
└── functions/
    └── minhas_funcoes.fish
```

### Gerenciador de plugins: Fisher

```fish
curl -sL https://raw.githubusercontent.com/jorgebucaran/fisher/main/functions/fisher.fish | source
fisher install jorgebucaran/fisher
```

### Plugins mais úteis

| Plugin | Função |
|---|---|
| `jorgebucaran/fisher` | O próprio gerenciador de plugins |
| `IlanCosman/tide` | Prompt customizável (equivalente ao Powerlevel10k) |
| `PatrickF1/fzf.fish` | Busca fuzzy integrada (histórico, arquivos, etc.) |
| `franciscolourenco/done` | Notificação quando um comando longo termina |
| `jethrokuan/z` | Navegação rápida por diretórios frequentes (`z`) |

Instalação:
```fish
fisher install IlanCosman/tide
fisher install PatrickF1/fzf.fish
fisher install franciscolourenco/done
fisher install jethrokuan/z
```

Os plugins instalados ficam registrados em `~/.config/fish/fish_plugins`, o que facilita restaurar tudo em outra máquina rodando `fisher update`.

### Autocomplete e sugestão por histórico

O Fish já traz sugestão por histórico **nativa** — aparece em cinza enquanto você digita, e aceita com `→` ou `Ctrl+F`. Não precisa de plugin para isso. Para reforçar:

- `PatrickF1/fzf.fish` (já listado acima) — troca `Ctrl+R` por busca fuzzy no histórico
- `jorgebucaran/autopair.fish` — fecha parênteses/aspas automaticamente

```fish
fisher install jorgebucaran/autopair.fish
```

---

## 6. Zsh modular

O Zsh puro não tem um sistema de módulos nativo como o Fish, mas dá para estruturar manualmente redirecionando o `ZDOTDIR` para dentro de `~/.config`.

**`~/.zshenv`** (arquivo na raiz — obrigatório, é o único lido antes do redirecionamento):
```zsh
export ZDOTDIR="$HOME/.config/zsh"
```

Estrutura sugerida dentro de `~/.config/zsh/`:

```
~/.config/zsh/
├── .zshrc
├── env.zsh
├── aliases.zsh
├── plugins.zsh
└── functions.zsh
```

No `.zshrc`, carregue os módulos:
```zsh
for f in "$ZDOTDIR"/*.zsh; do
  source "$f"
done
```

### Gerenciador de plugins: Zinit

Rápido e com lazy-loading (bom para não pesar o tempo de abertura do terminal):

```zsh
bash -c "$(curl --fail --show-error --silent --location https://raw.githubusercontent.com/zdharma-continuum/zinit/HEAD/scripts/install.sh)"
```

Instala em `~/.local/share/zinit`, já respeitando o padrão XDG.

### Plugins mais famosos

| Plugin | Função |
|---|---|
| `romkatv/powerlevel10k` | Prompt mais popular do Zsh, com wizard de configuração |
| `zsh-users/zsh-autosuggestions` | Sugestão de comandos com base no histórico |
| `zsh-users/zsh-syntax-highlighting` | Realce de sintaxe no prompt |
| `zsh-users/zsh-completions` | Completions extras para várias ferramentas |
| `Aloxaf/fzf-tab` | Substitui o menu de completions padrão por um com fzf |

**`plugins.zsh`:**
```zsh
source ~/.local/share/zinit/zinit.git/zinit.zsh

zinit light romkatv/powerlevel10k
zinit light zsh-users/zsh-autosuggestions
zinit light zsh-users/zsh-syntax-highlighting
zinit light zsh-users/zsh-completions
zinit light Aloxaf/fzf-tab
```

### Autocomplete e sugestão por histórico

O Zsh não tem sugestão por histórico nativa — por isso o `zsh-autosuggestions` é essencial. Para funcionar bem, vale ajustar a keybind de aceitar a sugestão e deixar o texto sugerido mais discreto:

```zsh
zinit light zsh-users/zsh-autosuggestions
bindkey '^[[C' forward-char  # seta direita aceita a sugestão inline
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=8'  # cor mais discreta da sugestão
```

O `zsh-completions` cobre o autocomplete "tradicional" (comandos, flags, caminhos), e o `fzf-tab` troca o menu de completion padrão por um navegável com fzf.

---

## 7. Personalizando o Kitty (transparência e visual)

Tudo isso vai no seu `theme.conf` ou `window.conf` modular.

### Transparência de fundo
```ini
background_opacity 0.85
dynamic_background_opacity yes
```
`dynamic_background_opacity` permite ajustar em tempo real com `Ctrl+Shift+A` seguido de `M` (mais opaco) ou `L` (menos opaco).

### Blur atrás do terminal
```ini
background_blur 20
```
Depende do compositor. Funciona nativamente em WMs como Hyprland/Sway; no GNOME (Mutter) padrão do Ubuntu, só funciona com uma extensão de blur instalada — vale testar, mas não é garantido.

### Imagem de fundo (opcional)
```ini
background_image ~/.config/kitty/wallpaper.png
background_image_layout scaled
background_tint 0.5
```

### Temas de cor prontos
Em vez de escrever as cores na mão, use o utilitário embutido do Kitty:
```bash
kitty +kitten themes
```
Abre um seletor interativo (Catppuccin, Tokyo Night, Dracula, Nord, etc.) e grava automaticamente um `theme.conf` — que já se encaixa na estrutura modular deste guia.

### Fonte
Uma boa fonte ajuda bastante quando há transparência. Se for usar `tide` (fish) ou `powerlevel10k` (zsh), use uma Nerd Font — os prompts desses plugins dependem de ícones especiais:
```ini
font_family      JetBrainsMono Nerd Font
bold_font        auto
italic_font      auto
font_size        12.0
```

### Padding e bordas (visual mais "clean")
```ini
window_padding_width 8
hide_window_decorations yes
```
`hide_window_decorations yes` remove a barra de título do GNOME — combina bem com a transparência, mas remove o botão de fechar via mouse (use `Ctrl+Shift+W` ou `Ctrl+Shift+Q`).

---

## 8. Alternando entre Fish e Zsh

Como cada shell mora no seu próprio diretório dentro de `~/.config` (`~/.config/fish` e `~/.config/zsh`), é possível ter os dois instalados e configurados ao mesmo tempo, e alternar entre eles com `chsh` sem que um sobrescreva a configuração do outro.

```bash
chsh -s $(which fish)   # usar Fish
chsh -s $(which zsh)    # usar Zsh
```

---

## Backup / versionamento

Como tudo fica dentro de `~/.config`, basta versionar as pastas:

```
~/.config/kitty/
~/.config/fish/
~/.config/zsh/
```

e o arquivo `~/.zshenv` (que precisa ser copiado manualmente para a home em uma instalação nova, já que fica fora do `.config`).
