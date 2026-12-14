import datetime
import os
import re

import redis
from flask import Flask, jsonify, request

app = Flask(__name__)
BUILD = os.getenv("BUILD_ID", "dev-local")

POLA_HALAMAN = re.compile(r"[a-z0-9-]{1,32}")


def kunci_kunjungan(halaman):
    if not POLA_HALAMAN.fullmatch(halaman):
        raise ValueError("Nama halaman tidak valid")
    return f"sentra:kunjungan:{halaman}"


def buat_klien():
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "127.0.0.1"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        db=int(os.getenv("REDIS_DB", "0")),
        socket_timeout=2,
        decode_responses=True,
    )


def klien():
    if app.config.get("REDIS_KLIEN") is None:
        app.config["REDIS_KLIEN"] = buat_klien()
    return app.config["REDIS_KLIEN"]


@app.route("/")
def index():
    return jsonify(
        service="sentra-digital-batamv2",
        status="running-v3",
        build=BUILD,
        time=datetime.datetime.now().isoformat(timespec="seconds"),
    )


@app.route("/health")
def health():
    return jsonify(status="ok"), 200


@app.route("/kunjungan/<halaman>", methods=["GET", "POST"])
def kunjungan(halaman):
    try:
        key = kunci_kunjungan(halaman)

        if request.method == "POST":
            jumlah = klien().incr(key)
        else:
            jumlah = klien().get(key)
            jumlah = int(jumlah) if jumlah is not None else 0

        return jsonify(halaman=halaman, kunjungan=jumlah), 200

    except ValueError as error:
        return jsonify(error=str(error)), 400
    except redis.exceptions.RedisError:
        return jsonify(error="Redis tidak tersedia"), 503


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
    )
