# 🩺 Troubleshooting

Problemas comuns ao clonar/copiar esta config numa máquina nova e como resolver.

## ⚠️ Requisito: Neovim 0.10+ (recomendado 0.11+)

Essa config usa `vim.uv` no bootstrap do `init.lua`, pra checar se o `lazy.nvim` já está instalado. Essa API só existe a partir do **Neovim 0.10**.

Se a sua versão for mais antiga, o Neovim mostra esse erro ao abrir:

```
Error while calling lua chunk...
attempt to index field 'uv' (a nil value)
```

E como consequência: nenhum plugin carrega, nenhuma estilização aparece, e comandos do NvChad (como `:MasonInstallAll`) somem com `Not an editor command`.

### Como checar sua versão

```bash
nvim --version
```

### 🐧 Atualizando no Ubuntu/Debian

O `apt` do Ubuntu costuma trazer uma versão bem antiga (ex: 0.9.5).

**Opção A — binário oficial, sem sudo (recomendado):**
```bash
cd ~
curl -LO https://github.com/neovim/neovim/releases/latest/download/nvim-linux-x86_64.tar.gz
tar xzf nvim-linux-x86_64.tar.gz
echo 'export PATH="$HOME/nvim-linux-x86_64/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

**Opção B — via apt (precisa de sudo):**
```bash
sudo add-apt-repository ppa:neovim-ppa/stable
sudo apt update && sudo apt install neovim
```

### 🪟 Atualizando no Windows
```powershell
winget upgrade Neovim.Neovim
```

### 🐧 Atualizando no Arch
```bash
sudo pacman -Syu neovim
```

---

## ⚠️ Copiei tudo certinho mas nada muda

Se você baixou o `.zip` do GitHub em vez de dar `git clone`, o conteúdo costuma extrair dentro de uma subpasta (ex: `nvchad-configs-main/`). Se essa pasta inteira for movida pra dentro de `~/.config/nvim` (ou `%LOCALAPPDATA%\nvim` no Windows), o `init.lua` não fica na raiz — e o Neovim ignora tudo, sem erro nenhum.

**Confira:**
```bash
# o init.lua precisa estar direto aqui, não numa subpasta
ls ~/.config/nvim
```

Dentro do nvim, também dá pra confirmar qual arquivo está sendo lido de fato:
```vim
:echo $MYVIMRC
```

---

## ✅ Checklist de instalação numa máquina nova

1. `nvim --version` → confirmar 0.10+ (idealmente 0.11+)
2. Clonar direto na pasta certa (evita o problema do zip aninhado):
   ```bash
   git clone https://github.com/vsslvini/nvchad-configs.git ~/.config/nvim
   ```
3. Abrir o `nvim` e esperar o Lazy.nvim baixar os plugins
4. Rodar `:MasonInstallAll`
