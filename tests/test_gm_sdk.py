import unittest

from gm_sdk import Client, ProtocolError, decode, encode, reference_exchange, serial_client
from unittest.mock import patch


class SDKTests(unittest.TestCase):
    def test_sm3_known_answer_and_random(self):
        client = Client(reference_exchange)
        self.assertEqual(client.sm3(b"abc").hex(),
                         "66c7f0f462eeedd9d1f2d46bdc10e4e24167c4875cf2f7a2297da02b8f4ba8e0")
        self.assertEqual(len(client.random_bytes(32)), 32)

    def test_serial_adapter_executes_same_protocol(self):
        payload = bytes(range(256))
        with patch("serial.Serial") as open_serial:
            stream = open_serial.return_value.__enter__.return_value
            incoming = []
            def write(line):
                incoming.append(reference_exchange(line))
                return len(line)
            stream.write.side_effect = write
            stream.read_until.side_effect = lambda *_args, **_kw: incoming.pop()
            with serial_client("TEST-PORT") as client:
                result = client.ir_send(payload)
        self.assertEqual(bytes.fromhex(result["received_hex"]), payload)
        self.assertEqual(result["path"], "simulated-ir")
        self.assertTrue(result["authenticated"])

    def test_rejects_timeout_and_mismatched_id(self):
        with self.assertRaisesRegex(ProtocolError, "timeout"):
            Client(lambda _frame: b"")
        def wrong_id(frame):
            reply = decode(reference_exchange(frame))
            reply["id"] += 1
            return encode(reply)
        with self.assertRaisesRegex(ProtocolError, "ID mismatch"):
            Client(wrong_id)

    def test_rejects_invalid_command_and_inputs(self):
        client = Client(reference_exchange)
        for command, args in (("erase", {}), ("random", {"length": 257}), ("sm3", {"data_hex": "00 01"})):
            with self.subTest(command=command):
                with self.assertRaises(ProtocolError):
                    client.call(command, **args)
