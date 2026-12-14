import fakeredis
import pytest

from app import app


@pytest.fixture
def redis_palsu():
    server = fakeredis.FakeServer()
    client = fakeredis.FakeRedis(
        server=server,
        decode_responses=True,
    )
    return client


@pytest.fixture
def client(redis_palsu):
    app.config["REDIS_KLIEN"] = redis_palsu

    with app.test_client() as test_client:
        yield test_client

    app.config["REDIS_KLIEN"] = None
