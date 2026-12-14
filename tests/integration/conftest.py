import os

import pytest
from app import app, buat_klien


@pytest.fixture(scope="session")
def redis_nyata():
    if os.getenv("REDIS_DB") != "15":
        pytest.fail("Integration test wajib menggunakan REDIS_DB=15")

    client = buat_klien()

    try:
        client.ping()
    except Exception as error:
        client.close()
        pytest.fail(f"Redis integration tidak tersedia: {error}")

    client.flushdb()

    try:
        yield client
    finally:
        client.flushdb()
        client.close()


@pytest.fixture
def client(redis_nyata):
    app.config["REDIS_KLIEN"] = redis_nyata

    try:
        with app.test_client() as test_client:
            yield test_client
    finally:
        app.config["REDIS_KLIEN"] = None
