"""One-way SM4-GCM record codec for a fresh, per-direction session key (host reference)."""
import struct
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

HEADER = struct.Struct(">2sBQH")
MAX_PAYLOAD = 2048

class Sender:
    def __init__(self, key):
        self.algorithm = algorithms.SM4(key)
        self.counter = 0

    def encode(self, payload):
        if len(payload) > MAX_PAYLOAD:
            raise ValueError("payload too long")
        seq = self.counter
        header = HEADER.pack(b"IR", 1, seq, len(payload))
        engine = Cipher(self.algorithm, modes.GCM(seq.to_bytes(12, "big"))).encryptor()
        engine.authenticate_additional_data(header)
        data = engine.update(payload) + engine.finalize()
        self.counter += 1
        return header + data + engine.tag

class Receiver:
    def __init__(self, key):
        self.algorithm = algorithms.SM4(key)
        self.highest = -1

    def decode(self, record):
        if len(record) < HEADER.size + 16:
            raise ValueError("short record")
        header = record[:HEADER.size]
        magic, version, seq, length = HEADER.unpack(header)
        if magic != b"IR" or version != 1 or length > MAX_PAYLOAD or len(record) != HEADER.size + length + 16:
            raise ValueError("invalid header or length")
        if seq <= self.highest:
            raise ValueError("duplicate or out-of-order record")
        engine = Cipher(self.algorithm, modes.GCM(seq.to_bytes(12, "big"),record[-16:])).decryptor()
        engine.authenticate_additional_data(header)
        try:
            payload = engine.update(record[HEADER.size:-16]) + engine.finalize()
        except InvalidTag as exc:
            raise ValueError("authentication failed") from exc
        self.highest = seq
        return payload
