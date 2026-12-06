"""Retrieve the original scoring inputs and verify their hashes before use."""
import hashlib
import subprocess
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / ".cache"


def cached(name, url, digest):
    path = CACHE / name
    if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
        return path
    data = subprocess.check_output(["curl", "--fail", "--location", "--silent",
                                    "--show-error", "--max-time", "120", url])
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Checksum mismatch for {name}")
    CACHE.mkdir(exist_ok=True)
    path.write_bytes(data)
    return path


if __name__ == "__main__":
    base = ("https://raw.githubusercontent.com/napolux/paroleitaliane/"
            "2951524b6d5b67986f542937cef16a54af63ff84/paroleitaliane/")
    cached("it_60k.txt", base + "60000_parole_italiane.txt",
           "2d8d2ea8f50eed05de6f0dbf99e07fafdc836889c14429f1cfa689ba762e803e")
    cached("it_words.txt", base + "660000_parole_italiane.txt",
           "1fc0688a5cc60366d9e849580d1fe9f87fe7bf4c8c996f2d2e640ada3610bc03")
