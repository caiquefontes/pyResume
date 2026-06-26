"""Configurações e constantes do projeto.

Define os caminhos padrão, padrões de nomenclatura de arquivos
e outras constantes utilizadas pelos serviços.
"""

import os
from pathlib import Path
from typing import Optional

# Diretório raiz do projeto (src/)
SRC_DIR = Path(__file__).resolve().parent

# Diretórios de armazenamento
MP3_DIR = SRC_DIR / "files" / "mp3" / "mp3processs"
TXT_DIR = SRC_DIR / "files" / "txt" / "txtprocesss"

# Assegura que os diretórios existam
MP3_DIR.mkdir(parents=True, exist_ok=True)
TXT_DIR.mkdir(parents=True, exist_ok=True)

# Formato do timestamp usado nos nomes dos arquivos
# Exemplo: 20260626
DATE_FORMAT = "%Y%m%d"

# Diretório do ffmpeg (instalado via winget)
FFMPEG_DIR = Path(
    r"C:\Users\cfontes\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-8.1.1-full_build\bin"
)

# Caminho absoluto do executável ffmpeg
FFMPEG_PATH: Optional[Path] = None
_ffmpeg_candidate = FFMPEG_DIR / "ffmpeg.exe"
if _ffmpeg_candidate.exists():
    FFMPEG_PATH = _ffmpeg_candidate