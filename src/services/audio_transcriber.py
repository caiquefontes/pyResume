"""Serviço para transcrição de áudio para texto utilizando Whisper (OpenAI).

O Whisper é executado localmente, sem necessidade de API externa.
Suporta diversos formatos de áudio (MP3, WAV, etc.) diretamente.
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

import whisper

from src.config import TXT_DIR, DATE_FORMAT, FFMPEG_DIR

logger = logging.getLogger(__name__)


def _ensure_ffmpeg_in_path() -> None:
    """Adiciona o diretório do ffmpeg ao PATH do processo atual.

    O Whisper depende do ffmpeg para carregar arquivos de áudio.
    Esta função garante que o ffmpeg seja encontrado.
    """
    if FFMPEG_DIR.exists():
        ffmpeg_bin = str(FFMPEG_DIR)
        current_path = os.environ.get("PATH", "")
        if ffmpeg_bin not in current_path:
            os.environ["PATH"] = ffmpeg_bin + os.pathsep + current_path
            logger.info("ffmpeg adicionado ao PATH: %s", ffmpeg_bin)


def transcribe_mp3_to_txt(
    mp3_path: Path,
    output_dir: Optional[Path] = None,
    filename_prefix: str = "",
    language: Optional[str] = "pt",
    model_size: str = "base",
) -> Path:
    """Transcreve um arquivo de áudio para texto usando Whisper.

    Args:
        mp3_path: Caminho para o arquivo de áudio (MP3, WAV, etc.).
        output_dir: Diretório de saída para o arquivo .txt.
                    Se não informado, usa src/files/txt/txtprocesss/.
        filename_prefix: Prefixo opcional para o nome do arquivo.
        language: Código do idioma para transcrição (ex: 'pt', 'en').
                  Se None, o Whisper detecta automaticamente.
        model_size: Tamanho do modelo Whisper ('tiny', 'base', 'small',
                    'medium', 'large'). Padrão: 'base'.

    Returns:
        Path para o arquivo .txt gerado.

    Raises:
        FileNotFoundError: Se o arquivo de áudio não existir.
        RuntimeError: Se a transcrição falhar.
    """
    # Garante que o ffmpeg esteja no PATH (Whisper usa ffmpeg internamente)
    _ensure_ffmpeg_in_path()

    mp3_path = Path(mp3_path)

    if not mp3_path.exists():
        raise FileNotFoundError(f"Arquivo de áudio não encontrado: {mp3_path}")

    if output_dir is None:
        output_dir = TXT_DIR

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Gera o timestamp para o nome do arquivo
    timestamp = datetime.now().strftime(DATE_FORMAT)

    # Nome base: usa o mesmo nome do MP3 (que já tem timestamp), só muda extensão
    audio_stem = mp3_path.stem
    txt_filename = f"{audio_stem}.txt"
    txt_path = output_dir / txt_filename

    logger.info("Iniciando transcrição com Whisper (modelo: %s)...", model_size)
    logger.info("Arquivo de áudio: %s", mp3_path)
    logger.info("Idioma: %s", language or "detecção automática")

    try:
        # Carrega o modelo Whisper
        logger.info("Carregando modelo Whisper '%s'...", model_size)
        model = whisper.load_model(model_size)

        # Executa a transcrição
        logger.info("Transcrevendo áudio... (isso pode levar alguns minutos)")
        result = model.transcribe(
            str(mp3_path),
            language=language,
            verbose=False,
        )

        text = result.get("text", "").strip()
        detected_language = result.get("language", "")

        if not text:
            raise RuntimeError(
                "Whisper não conseguiu transcrever o áudio. "
                "O áudio pode estar silencioso ou em formato inválido."
            )

        logger.info(
            "Transcrição concluída. Idioma detectado: %s",
            detected_language,
        )
        logger.info("Texto transcrito (%d caracteres).", len(text))

    except Exception as exc:
        logger.exception("Erro durante a transcrição com Whisper: %s", exc)
        raise RuntimeError(f"Falha na transcrição: {exc}") from exc

    # Salva o texto no arquivo
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(text)

    logger.info("Arquivo salvo em: %s", txt_path)
    return txt_path