import json

import pytest
from PIL import Image

from conftest import rodar, tem_ffmpeg, video
from longart import atrasos, blocos_gce


@pytest.mark.parametrize(("n", "total"), [(45, 150), (24, 167), (7, 100), (100, 200), (1, 9)])
def test_atrasos_add_up_to_the_loop(n, total):
    cs = atrasos(n, total)
    assert len(cs) == n
    assert sum(cs) == total
    assert max(cs) - min(cs) <= 1  # spread evenly, never two long frames where one short one fits


def test_blocos_gce_finds_every_frame_delay(tmp_path):
    destino = tmp_path / "x.gif"
    frames = [Image.new("RGB", (8, 8), (i * 40, 0, 0)) for i in range(5)]
    frames[0].save(destino, save_all=True, append_images=frames[1:], duration=[30, 40, 30, 40, 50], loop=0)
    b = destino.read_bytes()
    assert [b[p] | b[p + 1] << 8 for p in blocos_gce(b)] == [3, 4, 3, 4, 5]


@tem_ffmpeg
def test_pieces_match_the_background_loop(pecas):
    rel = json.loads((pecas / "relatorio.json").read_text(encoding="utf-8"))
    assert rel["quadros_gif"] == rel["quadros_video"] == 15
    assert rel["soma_atrasos_s"] == rel["loop_video_s"] == 1.5
    for nome, largura in (("principal", 506), ("lateral", 100)):
        b = (pecas / f"{nome}.gif").read_bytes()
        cs = [b[p] | b[p + 1] << 8 for p in blocos_gce(b)]
        assert len(cs) == 15 and sum(cs) == 150
        assert b[-1] == 0x21  # trailer swapped so Steam shows the piece at full width
        assert int.from_bytes(b[6:8], "little") == largura
        assert rel["pecas"][nome]["cabe_5mb"]


@tem_ffmpeg
def test_refuses_delays_under_2_cs(tmp_path, arte):
    rapido = video(tmp_path / "rapido.webm", 1240, 700, 60, 1)  # 60 frames in 100 cs: 1.67 cs each
    r = rodar("longart.py", "--background", rapido, "--art", arte, "--out", tmp_path / "out")
    assert r.returncode != 0
    assert "--step 2" in r.stderr
    assert not (tmp_path / "out").exists()  # nothing written
