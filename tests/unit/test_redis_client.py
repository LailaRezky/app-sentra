from unittest.mock import patch

from app import app, buat_klien, klien


def test_buat_klien_menggunakan_konfigurasi_environment(monkeypatch):
    monkeypatch.setenv("REDIS_HOST", "localhost")
    monkeypatch.setenv("REDIS_PORT", "6380")
    monkeypatch.setenv("REDIS_DB", "15")

    with patch("app.redis.Redis") as redis_mock:
        buat_klien()

    redis_mock.assert_called_once_with(
        host="localhost",
        port=6380,
        db=15,
        socket_timeout=2,
        decode_responses=True,
    )


def test_klien_membuat_klien_jika_belum_ada():
    app.config["REDIS_KLIEN"] = None

    try:
        with patch("app.buat_klien") as buat_mock:
            hasil = klien()

            assert hasil is buat_mock.return_value
            buat_mock.assert_called_once_with()
    finally:
        app.config["REDIS_KLIEN"] = None
