"""Ponto de entrada da aplicação.

Permite executar o fluxo completo: download de áudio do YouTube e
transcrição para texto, ou cada etapa individualmente.
"""

import argparse
import logging
import sys
from pathlib import Path

from src.config import MP3_DIR, TXT_DIR
from src.services.youtube_downloader import download_mp3_from_youtube
from src.services.audio_transcriber import transcribe_mp3_to_txt
from src.services.text_summarizer import (
    generate_apostilla_summary,
    save_apostilla,
)

logger = logging.getLogger(__name__)


def configure_logging(verbose: bool = False) -> None:
    """Configura o logging da aplicação.

    Args:
        verbose: Se True, define o nível como DEBUG. Caso contrário, INFO.
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def build_parser() -> argparse.ArgumentParser:
    """Constrói o parser de argumentos da CLI.

    Returns:
        ArgumentParser configurado.
    """
    parser = argparse.ArgumentParser(
        description="Download de áudio do YouTube e transcrição para texto.",
    )

    parser.add_argument(
        "url",
        nargs="?",
        help="URL do vídeo do YouTube para download.",
    )

    parser.add_argument(
        "--mp3",
        type=Path,
        help="Caminho para um arquivo MP3 existente para transcrição.",
    )

    parser.add_argument(
        "--output-mp3",
        type=Path,
        default=MP3_DIR,
        help=f"Diretório de saída para MP3 (padrão: {MP3_DIR}).",
    )

    parser.add_argument(
        "--output-txt",
        type=Path,
        default=TXT_DIR,
        help=f"Diretório de saída para TXT (padrão: {TXT_DIR}).",
    )

    parser.add_argument(
        "--language",
        type=str,
        default="pt",
        help="Idioma para transcrição (padrão: 'pt'). Use None para detecção automática.",
    )

    parser.add_argument(
        "--model",
        type=str,
        default="base",
        help="Tamanho do modelo Whisper: tiny, base, small, medium, large (padrão: base).",
    )

    parser.add_argument(
        "--prefix",
        type=str,
        default="",
        help="Prefixo para os nomes dos arquivos gerados.",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Ativa logs detalhados (DEBUG).",
    )

    parser.add_argument(
        "--only-download",
        action="store_true",
        help="Apenas baixa o MP3, sem transcrever.",
    )

    parser.add_argument(
        "--only-transcribe",
        action="store_true",
        help="Apenas transcreve um MP3 existente (requer --mp3).",
    )

    parser.add_argument(
        "--only-summary",
        action="store_true",
        help="Apenas gera a apostila a partir de um TXT existente (requer --txt).",
    )

    parser.add_argument(
        "--txt",
        type=Path,
        help="Caminho para um arquivo TXT existente para gerar a apostila.",
    )

    parser.add_argument(
        "--summary",
        action="store_true",
        help="Gera resumo em formato de apostila após a transcrição.",
    )

    parser.add_argument(
        "--sentences",
        type=int,
        default=10,
        help="Número de sentenças no resumo (padrão: 10).",
    )

    parser.add_argument(
        "--algorithm",
        type=str,
        default="lsa",
        choices=["lsa", "text_rank"],
        help="Algoritmo de sumarização: 'lsa' ou 'text_rank' (padrão: lsa).",
    )

    return parser


def run_download_and_transcribe(args: argparse.Namespace) -> None:
    """Executa o fluxo completo de download e transcrição.

    Args:
        args: Argumentos parseados da linha de comando.
    """
    mp3_path: Path | None = None
    txt_path: Path | None = None

    # --- Modo apenas resumo (Etapa 3 isolada) ---
    if args.only_summary:
        if not args.txt or not args.txt.exists():
            logger.error(
                "A opção --only-summary requer --txt <caminho> para um arquivo existente."
            )
            sys.exit(1)
        logger.info("=== Modo apenas resumo: Etapa 3 ===")
        txt_path = args.txt
        text_content = txt_path.read_text(encoding="utf-8")
        title = txt_path.stem.replace("_", " ").title()
        summary_text = generate_apostilla_summary(
            text=text_content,
            title=title,
            language="portuguese",
            sentences_count=args.sentences,
            algorithm=args.algorithm,
        )
        apostilla_path = save_apostilla(
            summary_text=summary_text,
            output_dir=args.output_txt,
            filename_prefix=args.prefix,
            base_name="apostilla",
        )
        logger.info("Apostila gerada: %s", apostilla_path)
        logger.info("Processo concluído com sucesso!")
        logger.info("TXT: %s", txt_path)
        logger.info("Apostila: %s", apostilla_path)
        return

    # --- Etapa 1: Download do MP3 ---
    if args.url and not args.only_transcribe:
        logger.info("=== Etapa 1: Download do MP3 do YouTube ===")
        mp3_path = download_mp3_from_youtube(
            url=args.url,
            output_dir=args.output_mp3,
            filename_prefix=args.prefix,
        )
    elif args.mp3:
        mp3_path = args.mp3
    else:
        logger.error(
            "Nenhuma URL ou arquivo MP3 fornecido. "
            "Use 'python -m src.main <url>' ou '--mp3 <caminho>'."
        )
        sys.exit(1)

    # --- Etapa 2: Transcrição ---
    if args.only_download:
        logger.info("Modo apenas download. Transcrição ignorada.")
        return

    if mp3_path is None:
        logger.error("Nenhum arquivo MP3 disponível para transcrição.")
        sys.exit(1)

    logger.info("=== Etapa 2: Transcrição do MP3 para texto ===")
    txt_path = transcribe_mp3_to_txt(
        mp3_path=mp3_path,
        output_dir=args.output_txt,
        filename_prefix=args.prefix,
        language=args.language,
        model_size=args.model,
    )

    # --- Etapa 3: Geração de resumo (opcional) ---
    if args.summary:
        logger.info("=== Etapa 3: Gerando resumo em formato de apostila ===")
        text_content = txt_path.read_text(encoding="utf-8")
        title = txt_path.stem.replace("_", " ").title()
        summary_text = generate_apostilla_summary(
            text=text_content,
            title=title,
            language="portuguese",
            sentences_count=args.sentences,
            algorithm=args.algorithm,
        )
        apostilla_path = save_apostilla(
            summary_text=summary_text,
            output_dir=args.output_txt,
            filename_prefix=args.prefix,
            base_name="apostilla",
        )
        logger.info("Apostila gerada: %s", apostilla_path)

    logger.info("Processo concluído com sucesso!")
    logger.info("MP3: %s", mp3_path)
    logger.info("TXT: %s", txt_path)
    if args.summary:
        logger.info("Apostila: %s", apostilla_path)


def main() -> None:
    """Ponto de entrada principal da CLI."""
    parser = build_parser()
    args = parser.parse_args()

    configure_logging(verbose=args.verbose)

    # Validações básicas
    if args.only_transcribe and not args.mp3:
        parser.error("A opção --only-transcribe requer --mp3 <caminho>.")

    if args.only_summary and not args.txt:
        parser.error("A opção --only-summary requer --txt <caminho>.")

    if not args.only_summary and not args.url and not args.mp3:
        parser.error(
            "Forneça uma URL do YouTube ou um arquivo MP3 com --mp3."
        )

    try:
        run_download_and_transcribe(args)
    except Exception as exc:
        logger.exception("Erro durante a execução: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()