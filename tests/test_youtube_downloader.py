"""Testes unitários para o serviço de download do YouTube."""

import subprocess
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from src.services.youtube_downloader import download_mp3_from_youtube


class TestDownloadMp3FromYouTube:
    """Testes para a função download_mp3_from_youtube."""

    @patch("src.services.youtube_downloader.subprocess.run")
    @patch("src.services.youtube_downloader.datetime")
    def test_download_success(
        self, mock_datetime: MagicMock, mock_run: MagicMock, tmp_path: Path
    ) -> None:
        """Verifica se o download retorna o caminho do arquivo MP3."""
        from datetime import datetime

        # Congela o datetime para um timestamp conhecido
        mock_datetime.now.return_value = datetime(2026, 6, 26, 8, 0, 0)

        output_dir = tmp_path / "mp3"
        output_dir.mkdir(parents=True)

        test_file = output_dir / "20260626_test_video.mp3"
        test_file.touch()

        mock_run.return_value = MagicMock(returncode=0)

        result = download_mp3_from_youtube(
            url="https://www.youtube.com/watch?v=test123",
            output_dir=output_dir,
        )

        assert result == test_file
        assert result.suffix == ".mp3"
        assert result.parent == output_dir

    @patch("src.services.youtube_downloader.subprocess.run")
    def test_download_failure(self, mock_run: MagicMock, tmp_path: Path) -> None:
        """Verifica se uma falha no subprocess levanta CalledProcessError."""
        output_dir = tmp_path / "mp3_fail"
        output_dir.mkdir(parents=True)

        mock_run.side_effect = subprocess.CalledProcessError(
            returncode=1, cmd="yt-dlp", stderr="Erro simulado"
        )

        with pytest.raises(subprocess.CalledProcessError):
            download_mp3_from_youtube(
                url="https://www.youtube.com/watch?v=invalid",
                output_dir=output_dir,
            )

    @patch("src.services.youtube_downloader.subprocess.run")
    def test_download_no_file_generated(
        self, mock_run: MagicMock, tmp_path: Path
    ) -> None:
        """Verifica se levanta FileNotFoundError quando nenhum MP3 é gerado."""
        output_dir = tmp_path / "mp3_empty"
        output_dir.mkdir(parents=True)

        mock_run.return_value = MagicMock(returncode=0)

        with pytest.raises(FileNotFoundError):
            download_mp3_from_youtube(
                url="https://www.youtube.com/watch?v=none",
                output_dir=output_dir,
            )