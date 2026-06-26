"""Testes unitários para o serviço de transcrição com Whisper."""

from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from src.services.audio_transcriber import transcribe_mp3_to_txt


class TestTranscribeMp3ToTxt:
    """Testes para a função transcribe_mp3_to_txt com Whisper."""

    @patch("src.services.audio_transcriber.whisper.load_model")
    @patch("src.services.audio_transcriber.datetime")
    def test_transcribe_success(
        self,
        mock_datetime: MagicMock,
        mock_load_model: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Verifica se a transcrição retorna o caminho do arquivo .txt."""
        from datetime import datetime

        # Congela o datetime
        mock_datetime.now.return_value = datetime(2026, 6, 26, 8, 0, 0)

        # Cria um MP3 falso
        mp3_path = tmp_path / "test_audio.mp3"
        mp3_path.touch()

        # Mock do modelo Whisper
        mock_model = MagicMock()
        mock_load_model.return_value = mock_model
        mock_model.transcribe.return_value = {
            "text": "Texto transcrito de exemplo.",
            "language": "pt",
        }

        # Diretório de saída
        output_dir = tmp_path / "txt"
        output_dir.mkdir(parents=True)

        result = transcribe_mp3_to_txt(
            mp3_path=mp3_path,
            output_dir=output_dir,
            language="pt",
        )

        expected_path = output_dir / "test_audio.txt"
        assert result == expected_path
        assert result.suffix == ".txt"

        # Verifica se o Whisper foi chamado corretamente
        mock_load_model.assert_called_once_with("base")
        mock_model.transcribe.assert_called_once_with(
            str(mp3_path),
            language="pt",
            verbose=False,
        )

        # Verifica o conteúdo salvo
        with open(result, "r", encoding="utf-8") as f:
            content = f.read()
        assert content == "Texto transcrito de exemplo."

    def test_transcribe_file_not_found(self) -> None:
        """Verifica se levanta FileNotFoundError quando o MP3 não existe."""
        with pytest.raises(FileNotFoundError):
            transcribe_mp3_to_txt(
                mp3_path=Path("/caminho/inexistente.mp3"),
            )

    @patch("src.services.audio_transcriber.whisper.load_model")
    def test_transcribe_empty_text(
        self,
        mock_load_model: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Verifica se levanta RuntimeError quando o texto é vazio."""
        mp3_path = tmp_path / "test_empty.mp3"
        mp3_path.touch()

        mock_model = MagicMock()
        mock_load_model.return_value = mock_model
        mock_model.transcribe.return_value = {
            "text": "",
            "language": "pt",
        }

        with pytest.raises(RuntimeError, match="não conseguiu transcrever"):
            transcribe_mp3_to_txt(
                mp3_path=mp3_path,
                output_dir=tmp_path / "txt_empty",
            )

    @patch("src.services.audio_transcriber.whisper.load_model")
    def test_transcribe_model_error(
        self,
        mock_load_model: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Verifica se levanta RuntimeError quando o Whisper falha."""
        mp3_path = tmp_path / "test_error.mp3"
        mp3_path.touch()

        mock_model = MagicMock()
        mock_load_model.return_value = mock_model
        mock_model.transcribe.side_effect = Exception("Erro interno do Whisper")

        with pytest.raises(RuntimeError, match="Falha na transcrição"):
            transcribe_mp3_to_txt(
                mp3_path=mp3_path,
                output_dir=tmp_path / "txt_error",
            )