import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

PASTA = Path(__file__).resolve().parent.parent / "steam_artwork_sync"
sys.path.insert(0, str(PASTA))  # the tools import each other by module name, as when run as scripts

tem_ffmpeg = pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="needs ffmpeg and ffprobe on PATH")


def rodar(script: str, *args, **kw) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(PASTA / script), *map(str, args)], check=False, capture_output=True, text=True, **kw)


def video(destino: Path, largura: int, altura: int, fps: int, segundos: float) -> Path:
    """A small synthetic background loop, encoded like the Points Shop ones (WebM)."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    f"testsrc2=size={largura}x{altura}:rate={fps}:duration={segundos}",
                    "-c:v", "libvpx", "-b:v", "1M", "-deadline", "realtime", str(destino)], check=True)
    return destino


@pytest.fixture(scope="session")
def fundo(tmp_path_factory) -> Path:
    # 1240x1200 covers the default showcase position (main x 495, side x 1010, y 256) and the demo.py crop
    return video(tmp_path_factory.mktemp("fundo") / "fundo.webm", 1240, 1200, 10, 1.5)


@pytest.fixture(scope="session")
def arte(tmp_path_factory) -> Path:
    """Black art with a white block: the black must disappear into the background, the white must stay."""
    im = Image.new("RGB", (615, 400), (0, 0, 0))
    ImageDraw.Draw(im).rectangle((40, 40, 260, 260), fill=(255, 255, 255))
    destino = tmp_path_factory.mktemp("arte") / "arte.png"
    im.save(destino)
    return destino


@pytest.fixture(scope="session")
def pecas(tmp_path_factory, fundo, arte) -> Path:
    saida = tmp_path_factory.mktemp("pecas")
    r = rodar("longart.py", "--background", fundo, "--art", arte, "--out", saida)
    assert r.returncode == 0, r.stderr
    return saida
