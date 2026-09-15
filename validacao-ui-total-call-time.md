# Validação de UI — teste de total call time

## Por que validar a UI

Já houve issue em que o valor persistiu certo, o log mostrou certo, e a tela
não exibiu o tempo. Validação por log e por arquivo não pega esse tipo de
falha, porque o bug está na camada de apresentação. Por isso a asserção
visual entra como etapa separada, e não como reforço do que o log já disse.

A tela em questão é aberta por um código MMI e mostra um cabeçalho e uma
linha com o tempo contabilizado. É uma tela simples, de texto. Isso importa
na hora de escolher a ferramenta.

---

## As opções, do mais barato pro mais caro

### 1. Árvore de acessibilidade (UiAutomator)

Lê a hierarquia de views que o sistema já expõe. Você busca um nó por
`resource-id`, `text`, `content-desc` ou `class` e compara o conteúdo.

- Determinístico: mesma entrada, mesmo resultado, sempre
- Rápido, na casa de milissegundos
- Mensagem de erro clara quando falha (o nó não existe, ou o texto não bate)
- Não depende de resolução de tela, tema, ou densidade

Limitação: só enxerga o que a view expõe. Se a tela desenha o texto direto
num canvas, a árvore vem vazia.

**Cobre o caso do total call time se o tempo aparecer no dump.** Essa é a
primeira coisa a verificar.

### 2. Template matching (OpenCV)

Tira screenshot e procura um recorte de referência dentro dela com
`cv2.matchTemplate`. Não precisa de treino nem de modelo.

- Resolve "esse elemento está na tela" quando a árvore não ajuda
- Umas vinte linhas de código
- Quebra com mudança de resolução, tema claro/escuro, ou redesenho de UI
- Responde presença, não conteúdo: não serve pra ler um número variável

Serve pra ícone fixo. Não serve pro cronômetro.

### 3. OCR (Tesseract, ML Kit)

Extrai texto da imagem. É a saída quando o valor é desenhado e a árvore não
o expõe.

- Consegue ler número variável a partir de pixel
- Sujeito a erro de leitura: confunde 0 com O, 1 com l
- Exige tolerância e normalização no parser
- Mais lento e mais frágil que a árvore

Use apenas se o degrau 1 falhar.

### 4. Modelo de visão treinado

Faz sentido pra reconhecer ícones variáveis, em muitos temas, idiomas e
versões de One UI, como investimento compartilhado entre vários testes.

Pro caso do total call time é desproporcional: o que precisa ser validado é
um número em um `TextView`, não um ícone. Vale perguntar ao time qual caso
de uso motivou o modelo, porque provavelmente é outro (ícone de sinal,
roaming, ícones de status bar), e aí são dois problemas diferentes.

---

## Como decidir em quinze minutos

Com a tela aberta no device:

```bash
adb shell uiautomator dump /sdcard/dump.xml
adb pull /sdcard/dump.xml
```

Abre o XML e procura o texto do tempo.

- **Achou** → degrau 1. Anota `resource-id`, `class` e `package`.
- **Não achou, mas os outros elementos estão lá** → o texto é desenhado.
  Degrau 3.
- **Árvore quase vazia** → provável `FLAG_SECURE`, SurfaceView ou WebView.
  Degrau 2 ou 3, e vale conversar com o time antes.

Esse dump é o que decide a discussão, e é mais rápido que argumentar.

---

## As três asserções do teste

O bug antigo tinha uma forma específica, então cada parte dela precisa de
uma asserção própria.

1. **A tela abriu.** O nó raiz existe e o `package` é o esperado. Sem isso,
   as outras duas dão falso negativo.
2. **O campo do tempo existe na árvore.** Se o elemento sumiu, falhou.
3. **O texto não está vazio nem em placeholder, e o valor bate.** Um
   `TextView` vazio continua aparecendo na árvore com `text=""`. "Existe"
   não basta, tem que comparar conteúdo.

A terceira é a que pega a issue.

---

## Detalhes que costumam morder

**Formato.** Se o arquivo guarda 7200 e a tela mostra `02:00:00`, o teste
precisa converter antes de comparar. Anota o formato exato do dump,
incluindo zero à esquerda e separador.

**Idioma.** Se a tela roda em locale diferente, o texto do cabeçalho muda.
Ancora o seletor no `resource-id`, que não muda, e não no texto.

**Timing.** O dump tirado antes da tela terminar de renderizar volta
incompleto. Espera o elemento aparecer com timeout, em vez de usar sleep
fixo.

**Estado anterior.** Se a tela já estava aberta de um teste anterior, pode
estar mostrando valor velho. Fecha e abre de novo antes de medir.

---

## Evidência

Mesmo validando pela árvore, tira o screenshot:

```bash
adb exec-out screencap -p > tela.png
```

Não como asserção, e sim como anexo do relatório. Quando alguém questionar o
resultado daqui a alguns meses, a imagem responde sozinha. Guarda junto o
XML do dump e a linha de log com o valor lido do arquivo. Os três juntos
contam a história inteira: o que foi gravado, o que a árvore expôs, e o que
apareceu na tela.

---

## Sobre as duas coisas chamadas UiAutomator

São bibliotecas diferentes com nome parecido.

- **`androidx.test.uiautomator`** é a oficial do Android. Kotlin ou Java,
  roda como teste instrumentado dentro do device. É a que frameworks de
  teste corporativos costumam usar.
- **`uiautomator2` (openatx)** é uma biblioteca Python que roda no PC e
  conversa com um agente instalado no device. Muito mais rápida de
  experimentar, boa pra prototipar e aprender.

Os conceitos são os mesmos nas duas: seletor, árvore de acessibilidade,
espera por elemento, leitura de texto. O que você aprende numa transfere
direto pra outra. Pra experimentar em casa, a de Python economiza bastante
tempo de setup.
