import secrets
import unittest
from link_demo import Sender, Receiver

class LinkCases(unittest.TestCase):
    def setUp(self):
        key = secrets.token_bytes(16)
        self.tx, self.rx = Sender(key), Receiver(key)

    def test_binary_and_empty(self):
        for data in (b"", bytes(range(256)), bytes(2048)):
            self.assertEqual(self.rx.decode(self.tx.encode(data)),data)

    def test_replay(self):
        frame = self.tx.encode(b"UART")
        self.rx.decode(frame)
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.rx.decode(frame)

    def test_modified_frame_keeps_receiver_state(self):
        record = self.tx.encode(b"serial data")
        damaged = bytearray(record)
        damaged[-1] ^= 1
        with self.assertRaisesRegex(ValueError,"authentication"):
            self.rx.decode(bytes(damaged))
        self.assertEqual(self.rx.decode(record),b"serial data")
