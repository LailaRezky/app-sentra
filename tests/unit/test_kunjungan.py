import pytest


@pytest.mark.parametrize(
    "halaman",
    ["beranda", "produk-01", "a", "x" * 32],
)
def test_nama_halaman_valid(client, halaman):
    response = client.get(f"/kunjungan/{halaman}")

    assert response.status_code == 200
    assert response.get_json()["kunjungan"] == 0


@pytest.mark.parametrize(
    "halaman",
    ["", "Beranda", "a b", "x" * 33, "beranda;FLUSHALL"],
)
def test_nama_halaman_tidak_valid(client, halaman):
    response = client.post(f"/kunjungan/{halaman}")

    assert response.status_code in (400, 404)


def test_post_menambah_kunjungan(client):
    pertama = client.post("/kunjungan/beranda")
    kedua = client.post("/kunjungan/beranda")

    assert pertama.get_json()["kunjungan"] == 1
    assert kedua.get_json()["kunjungan"] == 2


def test_get_membaca_kunjungan(client):
    client.post("/kunjungan/produk")
    response = client.get("/kunjungan/produk")

    assert response.status_code == 200
    assert response.get_json()["kunjungan"] == 1
