import base64
import re
import time

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Protocol.KDF import HKDF
from Crypto.Util.Padding import unpad


def decode_base64_url(encoded):
    """Decode base64url encoded string"""
    # Add padding if needed
    padding = 4 - (len(encoded) % 4)
    if padding != 4:
        encoded += "=" * padding

    return base64.urlsafe_b64decode(encoded)


class InitSeed:
    @staticmethod
    def get_production_seed():
        """
        I didnt bother recreating the dynamic selection based on environment, we're always going to be working with production ("paris")
        """
        e = "OTZjNDUzOGNhODEwMTVhNWJlMGMxZD"
        timezone_info = "ViZDk1NzM4NDQ=ZTdlNzc5MzViOW"
        timezone_extras = "QxNGVlNmE2YjFmNDY3OTcwMjg3ODc="

        try:
            # Concatenate all three strings
            combined = e + timezone_info + timezone_extras

            substr_end = len(combined) - 44
            if substr_end <= 0:
                return str(int(time.time() * 1000))

            substring = combined[:substr_end]

            # Decode base64
            result = base64.b64decode(substring).decode("utf-8")
            return result

        except Exception:
            # Fallback to timestamp
            return str(int(time.time() * 1000))


def derive_session_key(infos) -> bytes:
    """
    Args:
        infos (str): Session infos in base64

    Returns:
        bytes: Derived AES-CBC key (16 bytes for 128-bit)
    """
    parts = infos.split(".")
    if len(parts) < 2:
        raise ValueError("Invalid Session Infos")

    # Decode parts
    salt = decode_base64_url(parts[0])
    context = decode_base64_url(parts[1])

    # Get initialization hex string from RNG
    init_hex = InitSeed.get_production_seed()

    # Convert hex string to bytes
    key_material = bytes.fromhex(init_hex)

    # Derive key using HKDF
    derived_key = HKDF(master=key_material, key_len=16, salt=salt, hashmod=SHA256, context=context)

    return derived_key


def decrypt_track_key(key, iv, unwrap_key):
    """
    Args:
        key (bytes): The wrapped/encrypted key data
        iv (bytes): Initialization vector for AES-CBC
        unwrap_key (bytes): Key for unwrapping

    Returns:
        bytes: Unwrapped key bytes
    """

    if unwrap_key is None:
        raise ValueError("No unwrap key provided")

    # Decrypt using AES-CBC
    cipher = AES.new(unwrap_key, AES.MODE_CBC, iv)
    decrypted_key = cipher.decrypt(key)

    # Remove PKCS7 padding
    try:
        unwrapped_key = unpad(decrypted_key, AES.block_size)
    except ValueError:
        unwrapped_key = decrypted_key

    return unwrapped_key


if __name__ == "__main__":
    session_infos = "9hJnIGtBdp3cr38-NwkB3g.bm9uZQ"  # obtained from the /start api endpoint
    key = "qbz-1.B_CFOhAc5L6TFquIBNVbnnb-Ju349TKk5_1PEG-OkAY.7qO54zAmrLlFFRcUoWyVAQ"  # obtained from the /file/url api endpoint
    parts = key.split(".")

    # obtain derivation/session key
    session_key = derive_session_key(session_infos)
    print(f"Session Key: {session_key.hex()}")

    key_parts = key.split(".")
    key = decode_base64_url(key_parts[1])
    iv = decode_base64_url(key_parts[2])

    track_key = decrypt_track_key(key, iv, session_key)

    print(f"Track Key: {track_key.hex()}")
