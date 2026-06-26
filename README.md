<<<<<<< HEAD
# pyResume
modulo python para conversao de mp3 em texto e interpreção de texto
=======
# GerarDocumento

Ferramenta para download de áudio de vídeos do YouTube e transcrição para texto.

## Funcionalidades

1. **Download de MP3 do YouTube** — Extrai o áudio de vídeos do YouTube e salva em formato MP3.
2. **Transcrição de áudio para texto** — Converte arquivos MP3 em texto utilizando reconhecimento de fala (Whisper).
3. **Geração de resumo em formato de apostila** — Cria resumos estruturados com introdução, índice e desenvolvimento a partir do texto transcrito (sumy).

## Estrutura do Projeto

```
GerarDocumento/
├── src/
│   ├── __init__.py
│   ├── config.py                 # Configurações e constantes
│   ├── main.py                   # Ponto de entrada (CLI)
│   ├── files/
│   │   ├── mp3/mp3process/       # MP3s processados
│   │   └── txt/txtprocess/       # Textos transcritos
│   └── services/
│       ├── __init__.py
│       ├── youtube_downloader.py  # Download do YouTube
│       └── audio_transcriber.py   # Transcrição de áudio
├── tests/
│   ├── __init__.py
│   ├── test_youtube_downloader.py
│   └── test_audio_transcriber.py
├── pyproject.toml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Instalação

### 1. Clone o repositório

```bash
git clone <url-do-repositorio>
cd GerarDocumento
```

### 2. Crie um ambiente virtual

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
.venv\Scripts\activate      # Windows
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Instale o `ffmpeg` (necessário para o yt-dlp processar áudio)

- **Windows**: `winget install ffmpeg` ou baixe de https://ffmpeg.org/
- **Linux**: `sudo apt install ffmpeg`
- **macOS**: `brew install ffmpeg`

## Uso

### Fluxo completo (download + transcrição)

```bash
python -m src.main "https://www.youtube.com/watch?v=SEU_VIDEO"
```

### Apenas download do MP3

```bash
python -m src.main "https://www.youtube.com/watch?v=SEU_VIDEO" --only-download
```

### Transcrever um MP3 existente

```bash
python -m src.main --mp3 caminho/para/audio.mp3
```

### Personalizar diretórios de saída

```bash
python -m src.main "URL" --output-mp3 ./meus_mp3s --output-txt ./meus_textos
```

### Especificar idioma (padrão: pt-BR)

```bash
python -m src.main "URL" --language en-US
```

### Modo verboso (logs detalhados)

```bash
python -m src.main "URL" --verbose
```

## Testes

```bash
pytest
```

Para ver a cobertura:

```bash
pytest --cov=src tests/
```

## Dependências

- **yt-dlp** — Download e conversão de áudio do YouTube
- **openai-whisper** — Transcrição de áudio para texto (executado localmente)
- **sumy** — Geração de resumos estruturados em formato de apostila
- **ffmpeg** — Processamento de áudio (necessário para yt-dlp e Whisper)

## Licença

MIT

## Exemplo de Uso

### 1. Fluxo completo (Download + Transcrição + Resumo)

```bash
# Download do YouTube, transcrição e geração de apostila
python -m src.main "https://www.youtube.com/watch?v=SEU_VIDEO" --summary --sentences 15
```

**Parâmetros opcionais:**
- `--sentences 15` — Número de sentenças no resumo (padrão: 10)
- `--algorithm text_rank` — Algoritmo de sumarização: `lsa` (padrão) ou `text_rank`
- `--language pt` — Idioma da transcrição (padrão: `pt` para português)
- `--model base` — Modelo Whisper: `tiny`, `base`, `small`, `medium`, `large` (padrão: `base`)

```bash
# Exemplo completo com todos os parâmetros
python -m src.main "https://www.youtube.com/watch?v=SEU_VIDEO" \
  --summary \
  --sentences 20 \
  --algorithm text_rank \
  --language pt \
  --model small \
  --prefix "aula_" \
  --output-mp3 ./meus_mp3s \
  --output-txt ./meus_textos \
  --verbose
```

**Arquivos gerados:**
- MP3: `./meus_mp3s/20260626_aula_NomeDoVideo.mp3`
- TXT: `./meus_textos/20260626_aula_NomeDoVideo.txt`
- Apostila: `./meus_textos/20260626apostilla.txt`

---

### 2. Apenas download do MP3

```bash
# Download sem transcrição
python -m src.main "https://www.youtube.com/watch?v=SEU_VIDEO" --only-download

# Com diretório e prefixo personalizados
python -m src.main "https://www.youtube.com/watch?v=SEU_VIDEO" \
  --only-download \
  --output-mp3 ./videos/baixados \
  --prefix "video_"
```

---

### 3. Apenas transcrição (MP3 existente)

```bash
# Transcrever um MP3 já baixado
python -m src.main --mp3 "caminho/para/audio.mp3" --only-transcribe

# Com idioma e modelo personalizados
python -m src.main --mp3 "caminho/para/audio.mp3" \
  --only-transcribe \
  --language en-US \
  --model medium \
  --output-txt ./transcricoes
```

---

### 4. Apenas geração de apostila (TXT existente)

**Útil quando o texto já foi transcrito e você quer apenas gerar o resumo.**

```bash
# Gerar apostila a partir de um TXT existente
python -m src.main --only-summary --txt "caminho/para/texto.txt"

# Com número de sentenças e algoritmo personalizados
python -m src.main --only-summary \
  --txt "src/files/txt/txtprocesss/20260626_Apresentacao_do_primeiro_modulo_da_Declaracao_de_Regimes_Especificos_-_DeRE.txt" \
  --sentences 15 \
  --algorithm lsa \
  --output-txt ./apostilas
```

---

### 5. Transcrição + Resumo (sem download)

```bash
# Transcrever MP3 existente e gerar apostila
python -m src.main --mp3 "caminho/para/audio.mp3" --summary --sentences 12
```

---

### 6. Personalização de diretórios

```bash
# Definir diretórios específicos para MP3 e TXT
python -m src.main "https://www.youtube.com/watch?v=SEU_VIDEO" \
  --output-mp3 ./meus_audios \
  --output-txt ./meus_textos \
  --summary
```

---

### 7. Modo verboso (logs detalhados)

```bash
# Ver logs detalhados para debug
python -m src.main "https://www.youtube.com/watch?v=SEU_VIDEO" --verbose --summary
```

---

## Estrutura da Apostila Gerada

A apostila segue o formato:

```
# Título do Vídeo

## Introdução
Primeiro parágrafo do texto transcrito (apresentação do tema).

## Índice
1. Primeiro tópico principal.
2. Segundo tópico principal.
3. Terceiro tópico principal.

## Desenvolvimento
Resumo estruturado com as sentenças mais relevantes extraídas pelo algoritmo LSA ou TextRank.
```

---

## Casos de Uso Comuns

### Caso 1: Processar vídeo completo (recomendado)
```bash
python -m src.main "URL_DO_YOUTUBE" --summary --sentences 15
python -m src.main "URL" --summary --sentences 15

```

### Caso 2: Texto já transcrito, apenas resumir
```bash
python -m src.main --only-summary --txt "texto_transcrito.txt" --sentences 10
python -m src.main --only-summary --txt "texto.txt" --sentences 15

```

### Caso 3: Apenas baixar para ouvir offline
```bash
python -m src.main "URL_DO_YOUTUBE" --only-download
python -m src.main "URL" --only-download

```

### Caso 4: Transcrever reunião em inglês
```bash
python -m src.main --mp3 "reuniao.mp3" --only-transcribe --language en-US --model medium
python -m src.main --mp3 "audio.mp3" --only-transcribe
```

### Personalização de diretórios
```bash
python -m src.main "URL" --output-mp3 ./audios --output-txt ./textos --summary
```

### Modo verboso (logs detalhados)
```bash
   python -m src.main "URL" --verbose --summary
```
>>>>>>> d74c515 (projeto inicial Resuma-se)
