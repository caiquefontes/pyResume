"""Serviço para geração de resumos estruturados em formato de apostila.

Utiliza a biblioteca sumy para sumarização de textos,
gerando uma estrutura didática com introdução, índice e tópicos.
"""

import logging
from pathlib import Path
from typing import Optional

from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.summarizers.lsa import LsaSummarizer
from sumy.summarizers.text_rank import TextRankSummarizer
from sumy.utils import get_stop_words

from src.config import TXT_DIR, DATE_FORMAT

logger = logging.getLogger(__name__)


def _get_summarizer(algorithm: str = "lsa"):
    """Retorna um summarizer do sumy conforme o algoritmo solicitado.

    Args:
        algorithm: 'lsa' ou 'text_rank'.

    Returns:
        Summarizer configurado.
    """
    if algorithm == "text_rank":
        return TextRankSummarizer()
    return LsaSummarizer()


def generate_apostilla_summary(
    text: str,
    title: str = "",
    language: str = "portuguese",
    sentences_count: int = 10,
    algorithm: str = "lsa",
) -> str:
    """Gera um resumo estruturado em formato de apostila.

    A estrutura gerada é:
    1. Título
    2. Introdução (primeiras sentenças do texto)
    3. Índice (lista de tópicos principais extraídos)
    4. Desenvolvimento (resumo dos tópicos)

    Args:
        text: Texto completo para resumir.
        title: Título do documento/apostila.
        language: Idioma do texto ('portuguese', 'english', etc.).
        sentences_count: Número de sentenças no resumo.
        algorithm: Algoritmo de sumarização ('lsa' ou 'text_rank').

    Returns:
        Texto formatado em formato de apostila.

    Raises:
        ValueError: Se o texto for vazio ou muito curto.
    """
    if not text or not text.strip():
        raise ValueError("Texto vazio para sumarização.")

    text = text.strip()

    # Separa parágrafos: primeiro por quebras de linha, se insuficiente,
    # divide por sentenças (ponto final) para criar parágrafos artificiais
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]

    if len(paragraphs) < 2:
        # Tenta dividir por sentenças para criar parágrafos
        import re
        sentences = re.split(r'(?<=[.!?])\s+', text)
        # Agrupa sentenças em parágrafos de ~3 sentenças cada
        paragraphs = []
        for i in range(0, len(sentences), 3):
            para = " ".join(sentences[i:i+3]).strip()
            if para:
                paragraphs.append(para)
            if len(paragraphs) >= 2:
                break

    if len(paragraphs) < 2:
        raise ValueError(
            "Texto muito curto para gerar uma apostila estruturada."
        )

    logger.info(
        "Gerando resumo: %d parágrafos, %d sentenças, algoritmo=%s",
        len(paragraphs),
        sentences_count,
        algorithm,
    )

    # Parse do texto completo
    parser = PlaintextParser.from_string(text, Tokenizer(language))

    # Configura o summarizer
    summarizer = _get_summarizer(algorithm)
    summarizer.stop_words = get_stop_words(language)

    # Gera sentenças resumidas
    summary_sentences = summarizer(parser.document, sentences_count)
    summary_text = " ".join(str(s) for s in summary_sentences)

    # Separa introdução (primeiro parágrafo) do resumo
    intro = paragraphs[0]
    body_paragraphs = paragraphs[1:]

    # Extrai tópicos principais (primeira sentença de cada parágrafo)
    topics = []
    for para in body_paragraphs:
        first_sentence = para.split(".")[0].strip()
        if first_sentence and len(first_sentence) > 10:
            topics.append(first_sentence + ".")

    # Monta a estrutura da apostila
    lines = []

    # Título
    if title:
        lines.append(f"# {title}\n")
    else:
        lines.append("# Apostila\n")

    # Introdução
    lines.append("## Introdução\n")
    lines.append(intro)
    lines.append("")

    # Índice
    lines.append("## Índice\n")
    for i, topic in enumerate(topics[: min(len(topics), 10)], start=1):
        lines.append(f"{i}. {topic}")
    lines.append("")

    # Desenvolvimento (resumo)
    lines.append("## Desenvolvimento\n")
    lines.append(summary_text)
    lines.append("")

    apostilla = "\n".join(lines)

    logger.info(
        "Apostila gerada: %d linhas, %d caracteres",
        len(lines),
        len(apostilla),
    )

    return apostilla


def save_apostilla(
    summary_text: str,
    output_dir: Optional[Path] = None,
    filename_prefix: str = "",
    base_name: str = "apostilla",
) -> Path:
    """Salva a apostila em arquivo .txt.

    Args:
        summary_text: Texto da apostila.
        output_dir: Diretório de saída. Se None, usa TXT_DIR.
        filename_prefix: Prefixo para o nome do arquivo.
        base_name: Nome base do arquivo.

    Returns:
        Path para o arquivo salvo.
    """
    if output_dir is None:
        output_dir = TXT_DIR

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = __import__("datetime").datetime.now().strftime(DATE_FORMAT)
    filename = f"{timestamp}{filename_prefix}{base_name}.txt"
    output_path = output_dir / filename

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(summary_text)

    logger.info("Apostila salva em: %s", output_path)
    return output_path