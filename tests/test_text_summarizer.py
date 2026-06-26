"""Testes unitários para o serviço de geração de apostila."""

from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from src.services.text_summarizer import (
    generate_apostilla_summary,
    save_apostilla,
)


class TestGenerateApostillaSummary:
    """Testes para a função generate_apostilla_summary."""

    def test_generate_success(self, tmp_path: Path) -> None:
        """Verifica se a apostila é gerada com estrutura correta."""
        text = """
        Este é o primeiro parágrafo da apostila com uma introdução sobre o tema.
        
        Este é o segundo parágrafo que fala sobre o primeiro tópico importante.
        Detalhes adicionais sobre o primeiro tópico são explicados aqui.
        
        Este é o terceiro parágrafo que aborda o segundo tópico principal.
        Mais informações relevantes são apresentadas neste trecho.
        
        Este é o quarto parágrafo com o terceiro tópico do conteúdo.
        Considerações finais são feitas ao final do texto.
        """

        result = generate_apostilla_summary(
            text=text,
            title="Apostila de Teste",
            language="portuguese",
            sentences_count=5,
            algorithm="lsa",
        )

        assert "# Apostila de Teste" in result
        assert "## Introdução" in result
        assert "## Índice" in result
        assert "## Desenvolvimento" in result
        assert "introdução" in result.lower()

    def test_generate_empty_text(self) -> None:
        """Verifica se levanta ValueError com texto vazio."""
        with pytest.raises(ValueError, match="Texto vazio"):
            generate_apostilla_summary(text="")

    def test_generate_short_text(self) -> None:
        """Verifica se levanta ValueError com texto muito curto."""
        with pytest.raises(ValueError, match="muito curto"):
            generate_apostilla_summary(
                text="Apenas um parágrafo curto sem conteúdo suficiente."
            )

    @patch("src.services.text_summarizer.TextRankSummarizer")
    def test_generate_with_text_rank(
        self,
        mock_summarizer_cls: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Verifica se o algoritmo text_rank é usado corretamente."""
        text = """
        Introdução sobre o assunto principal da apostila.
        
        Primeiro tópico com explicações detalhadas e exemplos práticos.
        
        Segundo tópico complementar ao primeiro com mais detalhes.
        
        Terceiro tópico final com conclusões importantes.
        """

        mock_summarizer = MagicMock()
        mock_summarizer_cls.return_value = mock_summarizer
        mock_summarizer.return_value = ["Resumo gerado pelo text_rank."]

        result = generate_apostilla_summary(
            text=text,
            title="Teste TextRank",
            language="portuguese",
            sentences_count=3,
            algorithm="text_rank",
        )

        assert "Resumo gerado pelo text_rank." in result


class TestSaveApostilla:
    """Testes para a função save_apostilla."""

    def test_save_success(self, tmp_path: Path) -> None:
        """Verifica se o arquivo é salvo corretamente."""
        summary_text = "# Apostila Teste\n\nConteúdo da apostila."
        output_path = save_apostilla(
            summary_text=summary_text,
            output_dir=tmp_path,
            filename_prefix="test_",
            base_name="apostilla",
        )

        assert output_path.exists()
        assert output_path.name.startswith("20260626")
        assert output_path.name.endswith("apostilla.txt")
        assert output_path.read_text(encoding="utf-8") == summary_text

    def test_save_default_params(self, tmp_path: Path) -> None:
        """Verifica se salva com parâmetros padrão."""
        summary_text = "Conteúdo padrão."
        output_path = save_apostilla(
            summary_text=summary_text,
            output_dir=tmp_path,
        )

        assert output_path.exists()
        assert "apostilla" in output_path.name