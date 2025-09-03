"""
Nodejs like buffer class
"""

import struct
from typing import Optional, Union


class Buffer:
    def __init__(self, data: Union[bytes, bytearray, int, list]):
        if isinstance(data, int):
            self.data = bytearray(data)
        elif isinstance(data, (bytes, bytearray)):
            self.data = bytearray(data)
        elif isinstance(data, list):
            self.data = bytearray(data)
        else:
            raise TypeError("Buffer data must be bytes, bytearray, int, or list")

    @property
    def length(self) -> int:
        return len(self.data)

    # Big Endian reads
    def readUInt8(self, offset: int = 0) -> int:
        if offset < 0 or offset >= len(self.data):
            raise IndexError("Index out of range")
        return self.data[offset]

    def readUInt16BE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 2 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack(">H", self.data[offset : offset + 2])[0]

    def readUInt32BE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 4 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack(">I", self.data[offset : offset + 4])[0]

    def readUInt64BE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 8 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack(">Q", self.data[offset : offset + 8])[0]

    def readInt8(self, offset: int = 0) -> int:
        if offset < 0 or offset >= len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack("b", self.data[offset : offset + 1])[0]

    def readInt16BE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 2 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack(">h", self.data[offset : offset + 2])[0]

    def readInt32BE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 4 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack(">i", self.data[offset : offset + 4])[0]

    def readInt64BE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 8 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack(">q", self.data[offset : offset + 8])[0]

    # Little Endian reads
    def readUInt16LE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 2 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack("<H", self.data[offset : offset + 2])[0]

    def readUInt32LE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 4 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack("<I", self.data[offset : offset + 4])[0]

    def readUInt64LE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 8 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack("<Q", self.data[offset : offset + 8])[0]

    def readInt16LE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 2 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack("<h", self.data[offset : offset + 2])[0]

    def readInt32LE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 4 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack("<i", self.data[offset : offset + 4])[0]

    def readInt64LE(self, offset: int = 0) -> int:
        if offset < 0 or offset + 8 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack("<q", self.data[offset : offset + 8])[0]

    # Float reads
    def readFloatBE(self, offset: int = 0) -> float:
        if offset < 0 or offset + 4 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack(">f", self.data[offset : offset + 4])[0]

    def readFloatLE(self, offset: int = 0) -> float:
        if offset < 0 or offset + 4 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack("<f", self.data[offset : offset + 4])[0]

    def readDoubleBE(self, offset: int = 0) -> float:
        if offset < 0 or offset + 8 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack(">d", self.data[offset : offset + 8])[0]

    def readDoubleLE(self, offset: int = 0) -> float:
        if offset < 0 or offset + 8 > len(self.data):
            raise IndexError("Index out of range")
        return struct.unpack("<d", self.data[offset : offset + 8])[0]

    # Variable length reads (Node.js specific)
    def readUIntBE(self, offset: int, byte_length: int) -> int:
        if byte_length < 1 or byte_length > 6:
            raise ValueError("byte_length must be between 1 and 6")
        if offset < 0 or offset + byte_length > len(self.data):
            raise IndexError("Index out of range")

        result = 0
        for i in range(byte_length):
            result = (result << 8) | self.data[offset + i]
        return result

    def readUIntLE(self, offset: int, byte_length: int) -> int:
        if byte_length < 1 or byte_length > 6:
            raise ValueError("byte_length must be between 1 and 6")
        if offset < 0 or offset + byte_length > len(self.data):
            raise IndexError("Index out of range")

        result = 0
        for i in range(byte_length):
            result |= self.data[offset + i] << (i * 8)
        return result

    def readIntBE(self, offset: int, byte_length: int) -> int:
        if byte_length < 1 or byte_length > 6:
            raise ValueError("byte_length must be between 1 and 6")

        result = self.readUIntBE(offset, byte_length)
        # Convert to signed if the most significant bit is set
        if result >= (1 << (byte_length * 8 - 1)):
            result -= 1 << (byte_length * 8)
        return result

    def readIntLE(self, offset: int, byte_length: int) -> int:
        if byte_length < 1 or byte_length > 6:
            raise ValueError("byte_length must be between 1 and 6")

        result = self.readUIntLE(offset, byte_length)
        # Convert to signed if the most significant bit is set
        if result >= (1 << (byte_length * 8 - 1)):
            result -= 1 << (byte_length * 8)
        return result

    # String methods
    def toString(self, encoding: str = "utf8", start: int = 0, end: Optional[int] = None) -> str:
        if end is None:
            end = len(self.data)

        if start < 0 or end > len(self.data) or start >= end:
            return ""

        slice_data = self.data[start:end]

        if encoding.lower() in ["utf8", "utf-8"]:
            return slice_data.decode("utf-8")
        elif encoding.lower() == "ascii":
            return slice_data.decode("ascii")
        elif encoding.lower() == "hex":
            return slice_data.hex()
        elif encoding.lower() in ["base64", "base64url"]:
            import base64

            if encoding.lower() == "base64":
                return base64.b64encode(slice_data).decode("ascii")
            else:
                return base64.urlsafe_b64encode(slice_data).decode("ascii")
        elif encoding.lower() == "binary":
            return "".join(chr(b) for b in slice_data)
        else:
            raise ValueError(f"Unknown encoding: {encoding}")

    # Slice method
    def slice(self, start: int = 0, end: Optional[int] = None) -> "Buffer":
        if end is None:
            end = len(self.data)
        return Buffer(self.data[start:end])

    # Subarray method (returns view, not copy)
    def subarray(self, start: int = 0, end: Optional[int] = None) -> memoryview:
        if end is None:
            end = len(self.data)
        return memoryview(self.data)[start:end]

    # Set method for copying data
    def set(self, source: Union["Buffer", bytes, bytearray, memoryview], offset: int = 0):
        if isinstance(source, Buffer):
            source_data = source.data
        elif isinstance(source, (bytes, bytearray)):
            source_data = source
        elif isinstance(source, memoryview):
            source_data = source.tobytes()
        else:
            raise TypeError("Source must be Buffer, bytes, bytearray, or memoryview")

        if offset < 0 or offset + len(source_data) > len(self.data):
            raise IndexError("Index out of range")

        self.data[offset : offset + len(source_data)] = source_data

    # Static methods
    @staticmethod
    def from_bytes(data: bytes) -> "Buffer":
        return Buffer(data)

    @staticmethod
    def from_hex(hex_string: str) -> "Buffer":
        return Buffer(bytes.fromhex(hex_string))

    @staticmethod
    def alloc(size: int, fill: int = 0) -> "Buffer":
        return Buffer([fill] * size)

    def __len__(self) -> int:
        return len(self.data)

    def __getitem__(self, index: int) -> int:
        return self.data[index]

    def __setitem__(self, index: int, value: int):
        self.data[index] = value

    def __bytes__(self) -> bytes:
        return bytes(self.data)

    def __repr__(self) -> str:
        hex_data = self.data[:50].hex() if len(self.data) > 50 else self.data.hex()
        truncated = "..." if len(self.data) > 50 else ""
        return f"Buffer({len(self.data)} bytes): {hex_data}{truncated}"
