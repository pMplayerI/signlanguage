import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "app"))
import index  # noqa: E402


def sign(*keys):
    text = ""
    for key in keys:
        text = index.conv_vie(key, text)
    return text


@pytest.mark.parametrize(
    "keys, word",
    [
        ("m a /", "má"), ("t i ^ m", "tim"), ("x i n", "xin"), ("n g h i ~", "nghĩ"), ("k y ~", "kỹ"),
        ("t o a / n", "toán"), ("t o a n /", "toán"), ("h o a \\", "hoà"), ("m a i /", "mái"), ("m a / i", "mái"),
        ("c u a ?", "của"), ("q u y /", "quý"), ("q u a ?", "quả"), ("g i a \\", "già"), ("g i \\", "gì"),
        ("n g u o , , i \\", "nguời"), ("n g u , o , i \\", "người"), ("đ u , o , c .", "được"),
        ("n g u y e ^ n ~", "nguyễn"), ("t i e ^ n g /", "tiếng"), ("v i e ^ t .", "việt"), ("k h u y u ?", "khuỷu"),
        ("a @ n", "ăn"), ("a ^ @", "ă"), ("a / \\", "à"), ("r u , o , u .", "rượu"),
    ],
)
def test_spells_vietnamese(keys, word):
    assert sign(*keys.split()) == word


def test_marks_without_a_vowel_change_nothing():
    assert sign("^") == sign("/") == ""
    assert sign("b", "/") == "b"
    assert sign("m", "a", "space", "?") == "ma "


def test_space_ok_and_delete():
    assert sign("space", "ok", "delete") == ""
    assert sign("a", "space", "b", "/", "delete", "ok") == "a _"


def test_reads_the_typed_text_aloud(monkeypatch, tmp_path):
    sent = []
    monkeypatch.setattr(index, "query", lambda payload: sent.append(payload) or b"ID3")
    monkeypatch.setattr(index.os.path, "dirname", lambda path: str(tmp_path))
    (tmp_path / "static").mkdir()

    assert index.create_sound(" xin chào ")
    assert sent == [{"inputs": "xin chào"}]
    assert (tmp_path / "static" / "audio.mp3").read_bytes() == b"ID3"


def test_reports_when_there_is_no_audio(monkeypatch):
    monkeypatch.setattr(index, "query", lambda payload: None)
    assert not index.create_sound("xin chào")
    assert not index.create_sound("  ")
