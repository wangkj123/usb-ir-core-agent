"""Host API and a reference endpoint for the N32S032 development kit."""

import argparse
import json
import secrets
from contextlib import contextmanager

from cryptography.hazmat.primitives import hashes

from link_demo import MAX_PAYLOAD, Receiver, Sender

VERSION = 1
KIT = "n32s032-usb-gm"
MAX_LINE = 8192
METHODS = ("info", "random", "sm3", "ir_send")


class ProtocolError(RuntimeError):
    """The endpoint rejected a request, or its reply could not be verified."""


def encode(message):
    return json.dumps(message, ensure_ascii=True, separators=(",", ":")).encode("ascii") + b"\n"


def decode(line):
    if not line or not line.endswith(b"\n") or len(line) > MAX_LINE:
        raise ProtocolError("missing newline, timeout, or oversized frame")
    try:
        message = json.loads(line)
    except (ValueError, UnicodeError) as error:
        raise ProtocolError("invalid JSON frame") from error
    if not isinstance(message, dict):
        raise ProtocolError("frame must be a JSON object")
    return message


def parse_hex(value):
    if not isinstance(value, str) or len(value) > MAX_PAYLOAD * 2:
        raise ValueError("invalid payload length")
    data = bytes.fromhex(value)
    if data.hex() != value.lower():
        raise ValueError("expected contiguous hexadecimal bytes")
    return data


class Client:
    """One request at a time over an exchange callable returning a reply line."""

    def __init__(self, exchange):
        self.exchange = exchange
        self.sequence = 0
        info = self.call("info")
        if info.get("kit") != KIT or info.get("protocol") != VERSION:
            raise ProtocolError("unexpected kit or protocol version")
        self.info = info

    def call(self, op, **args):
        self.sequence += 1
        request = encode({"v": VERSION, "id": self.sequence, "op": op, "args": args})
        if len(request) > MAX_LINE:
            raise ProtocolError("request exceeds maximum frame size")
        reply = decode(self.exchange(request))
        if reply.get("v") != VERSION or reply.get("id") != self.sequence:
            raise ProtocolError("response version or request ID mismatch")
        if reply.get("ok") is not True:
            raise ProtocolError(str(reply.get("error", "request failed")))
        try:
            result = reply["result"]
            if isinstance(result, dict):
                return result
        except KeyError:
            pass
        raise ProtocolError("missing or invalid result")

    def sm3(self, payload):
        return parse_hex(self.call("sm3", data_hex=payload.hex())["digest_hex"])

    def random_bytes(self, length):
        return parse_hex(self.call("random", length=length)["data_hex"])

    def ir_send(self, payload):
        return self.call("ir_send", data_hex=payload.hex())


@contextmanager
def serial_client(port, baudrate=115200, timeout=2.0):
    """Connect via a USB CDC port or a UART adapter with compatible firmware."""
    import serial

    with serial.Serial(port, baudrate=baudrate, timeout=timeout, write_timeout=timeout) as stream:
        def exchange(request):
            if stream.write(request) != len(request):
                raise ProtocolError("incomplete serial write")
            return stream.read_until(b"\n", size=MAX_LINE + 1)

        yield Client(exchange)


def reference_exchange(line):
    """Execute kit commands in software for development before board bring-up."""
    envelope = {"v": VERSION, "id": None, "ok": False}
    try:
        request = decode(line)
        envelope["id"] = request.get("id")
        if request.get("v") != VERSION or type(envelope["id"]) is not int:
            raise ValueError("unsupported version or invalid request ID")
        params = request.get("args")
        if not isinstance(params, dict):
            raise ValueError("args must be an object")
        op = request.get("op")
        if op == "info":
            result = {"kit": KIT, "protocol": VERSION, "backend": "host-reference", "commands": list(METHODS)}
        elif op == "random":
            length = params.get("length")
            if type(length) is not int or not 1 <= length <= 256:
                raise ValueError("length must be an integer between 1 and 256")
            result = {"data_hex": secrets.token_hex(length)}
        elif op == "sm3":
            digest = hashes.Hash(hashes.SM3())
            digest.update(parse_hex(params.get("data_hex")))
            result = {"digest_hex": digest.finalize().hex()}
        elif op == "ir_send":
            plaintext = parse_hex(params.get("data_hex"))
            key = secrets.token_bytes(16)
            frame = Sender(key).encode(plaintext)
            recovered = Receiver(key).decode(frame)
            result = {"path": "simulated-ir", "authenticated": True,
                      "record_bytes": len(frame), "received_hex": recovered.hex()}
        else:
            raise ValueError("unsupported operation")
    except (ValueError, ProtocolError) as error:
        return encode({**envelope, "error": str(error)})
    return encode({**envelope, "ok": True, "result": result})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    transport = parser.add_mutually_exclusive_group(required=True)
    transport.add_argument("--reference", action="store_true")
    transport.add_argument("--port", help="USB CDC or UART adapter port")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("command", choices=METHODS)
    parser.add_argument("value", nargs="?")
    args = parser.parse_args()
    if args.command != "info" and args.value is None:
        parser.error("this command requires a value")

    def execute(client):
        if args.command == "info":
            return client.info
        if args.command == "random":
            return {"data_hex": client.random_bytes(int(args.value)).hex()}
        if args.command == "sm3":
            return {"digest_hex": client.sm3(parse_hex(args.value)).hex()}
        return client.ir_send(parse_hex(args.value))

    try:
        if args.reference:
            result = execute(Client(reference_exchange))
        else:
            with serial_client(args.port, args.baud) as client:
                result = execute(client)
    except (OSError, ValueError, ProtocolError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
