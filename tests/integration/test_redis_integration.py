import pytest

pytestmark = pytest.mark.integration


def test_post_menyimpan_kunjungan_ke_redis(client, redis_nyata):
    response = client.post("/kunjungan/beranda")

    assert response.status_code == 200
    assert response.get_json()["kunjungan"] == 1
    assert redis_nyata.get("sentra:kunjungan:beranda") == "1"


def test_get_membaca_kunjungan_dari_redis(client, redis_nyata):
    redis_nyata.set("sentra:kunjungan:produk", 5)

    response = client.get("/kunjungan/produk")

    assert response.status_code == 200
    assert response.get_json()["kunjungan"] == 5


def test_koneksi_terpisah_melihat_data_redis(redis_nyata):
    redis_nyata.set("sentra:kunjungan:produk-01", 10)

    koneksi_lain = type(redis_nyata)(
        host=redis_nyata.connection_pool.connection_kwargs["host"],
        port=redis_nyata.connection_pool.connection_kwargs["port"],
        db=15,
        decode_responses=True,
    )

    try:
        assert koneksi_lain.get("sentra:kunjungan:produk-01") == "10"
    finally:
        koneksi_lain.close()


def test_increment_kunjungan_konkuren(client, redis_nyata):
    from concurrent.futures import ThreadPoolExecutor
    from app import app

    def tambah_kunjungan(_):
        with app.test_client() as client:
            response = client.post("/kunjungan/konkuren")
            assert response.status_code == 200

    with ThreadPoolExecutor(max_workers=10) as executor:
        list(executor.map(tambah_kunjungan, range(200)))

    assert redis_nyata.get("sentra:kunjungan:konkuren") == "200"
