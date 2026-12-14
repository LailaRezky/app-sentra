from unittest.mock import Mock

import redis

from app import app


def test_redis_gagal_mengembalikan_503():
    redis_mock = Mock()
    redis_mock.incr.side_effect = redis.exceptions.ConnectionError("ditolak")

    app.config["REDIS_KLIEN"] = redis_mock

    try:
        client = app.test_client()
        response = client.post("/kunjungan/beranda")

        assert response.status_code == 503
        assert response.get_json()["error"] == "Redis tidak tersedia"
        redis_mock.incr.assert_called_once_with("sentra:kunjungan:beranda")
    finally:
        app.config["REDIS_KLIEN"] = None
