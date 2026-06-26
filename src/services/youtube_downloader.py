"""Serviço para download de áudio MP3 de vídeos do YouTube.

Utiliza yt-dlp para realizar o download e conversão para MP3.
"""

import logging
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.config import MP3_DIR, DATE_FORMAT, FFMPEG_DIR

logger = logging.getLogger(__name__)


def download_mp3_from_youtube(
    url: str,
    output_dir: Optional[Path] = None,
    filename_prefix: str = "",
) -> Path:
    """Faz o download do áudio de um vídeo do YouTube em formato MP3.

    Args:
        url: URL do vídeo do YouTube.
        output_dir: Diretório de saída. Se não informado, usa o padrão
                    (src/files/mp3/mp3processs/).
        filename_prefix: Prefixo opcional para o nome do arquivo.

    Returns:
        Path para o arquivo MP3 baixado.

    Raises:
        FileNotFoundError: Se o arquivo MP3 não for gerado após o download.
        subprocess.CalledProcessError: Se o comando yt-dlp falhar.
    """
    if output_dir is None:
        output_dir = MP3_DIR

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Gera o timestamp para o nome do arquivo
    timestamp = datetime.now().strftime(DATE_FORMAT)

    # Template do nome do arquivo: {timestamp}{prefixo}_{titulo}.mp3
    # O yt-dlp substitui '%(title)s' pelo título do vídeo
    filename_template = f"{timestamp}{filename_prefix}_%(title)s.%(ext)s"
    output_template = str(output_dir / filename_template)

    logger.info("Iniciando download do áudio da URL: %s", url)
    logger.info("Diretório de saída: %s", output_dir)

    command = [
        "yt-dlp",
        "-x",                          # Extrair áudio
        "--audio-format", "mp3",       # Formato MP3
        "--audio-quality", "0",        # Melhor qualidade
        "-o", output_template,         # Template do nome do arquivo
        "--restrict-filenames",        # Remove acentos e caracteres especiais
        "--embed-thumbnail",           # Incluir thumbnail no MP3
        "--add-metadata",              # Adicionar metadados
        url,
    ]

    # Garante que o ffmpeg esteja acessível para o yt-dlp
    # O yt-dlp procura o ffmpeg no PATH do subprocesso
    env = os.environ.copy()
    if FFMPEG_DIR.exists():
        env["PATH"] = str(FFMPEG_DIR) + os.pathsep + env.get("PATH", "")
        logger.info("ffmpeg encontrado em: %s", FFMPEG_DIR)

    try:
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )
        logger.info("Download concluído com sucesso.")
        logger.debug("Stdout yt-dlp:\n%s", result.stdout)
    except subprocess.CalledProcessError as exc:
        logger.error(
            "Erro ao executar yt-dlp.\nStdout: %s\nStderr: %s",
            exc.stdout,
            exc.stderr,
        )
        # Exibe o erro detalhado no terminal para o usuário
        print("\n[ERRO] yt-dlp retornou erro:", file=sys.stderr)
        print(exc.stderr, file=sys.stderr)
        print(file=sys.stderr)
        raise

    # Localiza o arquivo MP3 gerado (o mais recente no diretório)
    mp3_files = sorted(output_dir.glob(f"{timestamp}{filename_prefix}*.mp3"))
    if not mp3_files:
        raise FileNotFoundError(
            f"Nenhum arquivo MP3 foi gerado em {output_dir} "
            f"com prefixo '{timestamp}{filename_prefix}'."
        )

    downloaded_file = mp3_files[-1]
    logger.info("Arquivo MP3 gerado: %s", downloaded_file)
    return downloaded_file