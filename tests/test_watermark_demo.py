from conftest import rodar, tem_ffmpeg
from longart import blocos_gce
from watermark import quadros_gif


def atrasos_de(gif):
    b = gif.read_bytes()
    return [b[p] | b[p + 1] << 8 for p in blocos_gce(b)]


@tem_ffmpeg
def test_watermark_keeps_the_timing(pecas, tmp_path):
    marcado = tmp_path / "marcado.gif"
    r = rodar("watermark.py", "--input", pecas / "principal.gif", "--out", marcado, "--text", "steamcommunity.com/id/test",
              "--center", "@test")
    assert r.returncode == 0, r.stderr
    assert atrasos_de(marcado) == atrasos_de(pecas / "principal.gif")
    assert marcado.read_bytes()[-1] == 0x21
    assert quadros_gif(marcado)[0].size == quadros_gif(pecas / "principal.gif")[0].size


@tem_ffmpeg
def test_watermark_side_piece_vertical(pecas, tmp_path):
    marcado = tmp_path / "lateral.gif"
    r = rodar("watermark.py", "--input", pecas / "lateral.gif", "--out", marcado, "--text", "steamcommunity.com/id/test", "--vertical")
    assert r.returncode == 0, r.stderr
    assert atrasos_de(marcado) == atrasos_de(pecas / "lateral.gif")


@tem_ffmpeg
def test_demo_runs_without_font(pecas, fundo, tmp_path):
    saida = tmp_path / "demo.gif"
    p, lat = pecas / "principal.gif", pecas / "lateral.gif"
    r = rodar("demo.py", "--background", fundo, "--regular", p, lat, "--synced", p, lat, "--out", saida, "--scale", "0.2")
    assert r.returncode == 0, r.stderr
    assert saida.stat().st_size > 0
