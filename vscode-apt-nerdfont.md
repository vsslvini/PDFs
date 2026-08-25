# Guia: Reinstalando o VSCode via APT + Configurando a Nerd Font no Terminal Integrado

Este guia cobre dois passos: remover uma instalação problemática do VSCode (Flatpak, com erro de `GLIBC`) e reinstalar via `apt`, e configurar corretamente a Nerd Font (instalada via `install.sh` do repositório oficial) no terminal integrado, pra que os ícones do prompt do fish/Tide apareçam certos.

---

## Índice

1. [Remover o VSCode (Flatpak e/ou apt antigo)](#1-remover-o-vscode-flatpak-eou-apt-antigo)
2. [Instalar o VSCode via APT (repositório oficial)](#2-instalar-o-vscode-via-apt-repositório-oficial)
3. [Confirmar a instalação](#3-confirmar-a-instalação)
4. [Descobrir o nome exato da Nerd Font instalada via install.sh](#4-descobrir-o-nome-exato-da-nerd-font-instalada-via-installsh)
5. [Configurar a fonte no terminal integrado do VSCode](#5-configurar-a-fonte-no-terminal-integrado-do-vscode)
6. [Testar](#6-testar)
7. [Troubleshooting](#7-troubleshooting)

---

## 1. Remover o VSCode (Flatpak e/ou apt antigo)

**Se tiver instalado via Flatpak:**
```bash
flatpak uninstall com.visualstudio.code
flatpak list | grep -i code   # confirma que sumiu
rm -rf ~/.var/app/com.visualstudio.code   # remove dados residuais do flatpak
```

**Se já tiver instalado via apt e quiser reinstalar do zero:**
```bash
sudo apt remove --purge code -y
sudo apt autoremove -y
```

> Isso remove o binário, mas preserva `~/.config/Code` (configurações, extensões, `settings.json`) — a menos que você também apague essa pasta manualmente. Se quiser começar 100% do zero:
> ```bash
> rm -rf ~/.config/Code ~/.vscode
> ```

---

## 2. Instalar o VSCode via APT (repositório oficial)

```bash
sudo apt update
sudo apt install wget gpg -y

wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > packages.microsoft.gpg
sudo install -D -o root -g root -m 644 packages.microsoft.gpg /etc/apt/keyrings/packages.microsoft.gpg

echo "deb [arch=amd64,arm64,armhf signed-by=/etc/apt/keyrings/packages.microsoft.gpg] https://packages.microsoft.com/repos/code stable main" | sudo tee /etc/apt/sources.list.d/vscode.list > /dev/null

rm -f packages.microsoft.gpg

sudo apt update
sudo apt install code -y
```

Essa via evita o erro `symbol lookup error ... GLIBC_PRIVATE` do Flatpak, porque o pacote `.deb` é compilado especificamente para a versão do Ubuntu da máquina — diferente do runtime sandboxed do Flatpak, que pode não bater com a `glibc` do sistema.

---

## 3. Confirmar a instalação

```bash
code --version
which code
```

---

## 4. Descobrir o nome exato da Nerd Font instalada via install.sh

Como você instalou clonando o repositório oficial e rodando `./install.sh JetBrainsMono`, a fonte já deve estar em `~/.local/share/fonts` (ou `~/.fonts`, dependendo da versão do script). Esse instalador registra **três variantes** da família:

| Variante | Nome típico | Uso |
|---|---|---|
| Padrão | `JetBrainsMono Nerd Font` | ícones podem ter largura variável |
| Mono | `JetBrainsMono Nerd Font Mono` | força largura fixa em todos os glifos — **essa é a que resolve o problema no VSCode** |
| Propo | `JetBrainsMono Nerd Font Propo` | ícones com largura proporcional (menor) |

Para confirmar o nome exato como instalado na sua máquina:

```bash
fc-cache -fv   # garante que o cache de fontes está atualizado
fc-list : family | grep -i jetbrains | sort -u
```

Procure na saída por uma linha contendo **"Nerd Font Mono"** — é esse nome, exatamente como aparece, que vai no `settings.json`.

---

## 5. Configurar a fonte no terminal integrado do VSCode

Abra as configurações em JSON: `Ctrl+Shift+P` → **"Preferences: Open User Settings (JSON)"**

Adicione (ou edite, se já existir a chave):

```json
{
  "terminal.integrated.fontFamily": "JetBrainsMono Nerd Font Mono",
  "terminal.integrated.fontSize": 13
}
```

> **Atenção ao nome**: `JetBrains Mono` (sem "Nerd Font" no meio) é a fonte original da JetBrains, sem os ícones — é fácil confundir e o VSCode aceita ela sem erro, só que os glifos do Tide simplesmente não existem nela. O nome certo tem que conter literalmente **"Nerd Font"**.

---

## 6. Testar

Force o reload da janela para garantir que a fonte nova seja aplicada (às vezes só abrir um terminal novo não é suficiente):

`Ctrl+Shift+P` → **"Developer: Reload Window"**

Depois abra um terminal integrado novo (`` Ctrl+` ``) e confira se os ícones do prompt (Tide) aparecem corretamente, sem quadrados ou caracteres quebrados.

---

## 7. Troubleshooting

**A lista do `fc-list` não mostra nenhuma variante "Nerd Font Mono":**
O `install.sh` pode ter sido rodado sem a flag certa, ou a fonte não foi totalmente extraída. Rode de novo apontando explicitamente:
```bash
cd caminho/do/repositorio/nerd-fonts
./install.sh JetBrainsMono
fc-cache -fv
```

**Configurou o nome certo mas os ícones continuam quebrados:**
- Confirme que não sobrou nenhuma configuração de fonte por workspace (`.vscode/settings.json` dentro do projeto) sobrescrevendo a configuração global de usuário.
- Verifique se o terminal integrado está mesmo usando o fish como shell padrão (`terminal.integrated.defaultProfile.linux` no `settings.json`), e não caiu de volta pro bash, que pode não ter o prompt do Tide configurado.

**O erro de `GLIBC` volta a aparecer em outro programa:**
Não é específico do VSCode — geralmente indica que algum outro Flatpak/AppImage na máquina foi compilado contra uma versão de `glibc` mais nova do que a do sistema. Nesses casos, prefira sempre instalar via `apt` (pacote nativo) quando disponível, evitando Flatpak/Snap nessa máquina específica.
