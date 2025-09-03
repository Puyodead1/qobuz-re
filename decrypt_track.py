from Crypto.Cipher import AES

from qobuz_utils import Buffer

QBZ_INIT_UUID = "c7c75df0fdd951e98fc22971e4acf8d2"
QBZ_SEGMENT_UUID = "3b42129256f35f75923663b69a1f52b2"

# decryption key lookup table
# you can add keys here
KEYS = {
    "6376427ce91a0687368ae705a33d17f2": "246fc21934cf267aa1c81a6c776d4c79",
    "cc92852aec07db7daa8629d35460342f": "bcfaf936d803441961602bf064f4206e",
    "fcf3d1a69a6ecdee9548d81976030c0d": "d03bc026652d4b6147705c27e905acac",  # Linkin Park, From Zero - The Emptiness Machine
}


def decrypt_segment(data: bytes, iv: bytes, key: bytes) -> bytes:
    cipher = AES.new(key, AES.MODE_CTR, initial_value=int.from_bytes(iv, "big"), nonce=b"")
    decrypted = cipher.decrypt(data)
    return decrypted


def parse_init_box(box, block_data: Buffer, offset, _, format_id):
    pos = offset + 28

    track_id = block_data.readUInt32BE(pos)
    pos += 4

    print(f"Track ID in init box: {track_id}")

    file_id = block_data.readUInt32BE(pos)
    pos += 4

    sample_rate = block_data.readUInt32BE(pos)
    pos += 4

    bits_per_sample = block_data.readUInt8(pos)
    pos += 1

    channels_count = block_data.readUInt8(pos)
    pos += 3

    samples_count = block_data.readUIntBE(pos, 6)
    pos += 6

    if format_id == 5:
        samples_count -= 1152

    # read init data
    init_data_len = block_data.readUInt16BE(pos)
    pos += 2

    init_data = block_data.slice(pos, pos + init_data_len)
    pos += init_data_len

    # read key id
    key_id_len = block_data.readUInt8(pos)
    pos += 1

    key_id = block_data.toString("hex", pos, pos + key_id_len)
    pos += key_id_len

    print(f"Key ID in init box: {key_id}")

    segment_count = block_data.readUInt16BE(pos)
    pos += 2

    init_box = {
        **box,
        "boxType": "QBZ_INIT_DATA_BOX",
        "initial_data_raw": init_data,
        "track_id": track_id,
        "file_id": file_id,
        "sample_rate": sample_rate,
        "bits_per_sample": bits_per_sample,
        "channels_count": channels_count,
        "samples_count": samples_count,
        "key_id": key_id,
        "segments": [],
    }

    # read segment table
    current_time = 0
    for i in range(segment_count):
        segment_length = block_data.readUInt32BE(pos)
        pos += 4

        segment_samples = block_data.readUInt32BE(pos)
        pos += 4

        if i == 0 and format_id == 5:
            segment_samples -= 1152

        duration = segment_samples / sample_rate

        segment_info = {
            "length": segment_length,
            "samples_count": segment_samples,
            "start_time": current_time,
            "duration": duration,
        }

        current_time += duration
        init_box["segments"].append(segment_info)

    return init_box


def parse_segment_box(box, block_data: Buffer, offset, key_id):
    pos = offset + 28

    data_size = block_data.readUInt32BE(pos)
    pos += 4

    iv_size = block_data.readUInt8(pos)
    pos += 1

    frame_start = offset + data_size

    frame_count = block_data.readUIntBE(pos, 3)
    pos += 3

    print(f"\nSegment with {frame_count} frames, data size: {data_size}, iv size: {iv_size}")

    segment = {**box, "boxType": "QBZ_SEGMENT_DATA_BOX", "frames": []}

    # get key
    key = KEYS.get(key_id)
    if not key:
        raise Exception("No key")
    key = bytes.fromhex(key)

    for i in range(frame_count):
        frame_length = block_data.readUInt32BE(pos)
        pos += 6

        flags = block_data.readUInt16BE(pos)
        pos += 2

        frame_end = frame_start + frame_length
        print(f"Parsing frame {i} at pos {pos}, end_pos {frame_end}")

        frame_info = {"length": frame_length, "flags": flags, "startOfFrame": frame_start}

        if flags != 0:
            # decrypt
            encrypted_data = block_data.slice(frame_start, frame_end)
            iv = bytearray(16)
            if iv_size > 0:
                iv[:iv_size] = block_data.subarray(pos, pos + iv_size)
            # print(f"iv: {iv.hex()}")
            decrypted_data = decrypt_segment(encrypted_data.data, iv, key)
            # print(f"Decryption successful: {encrypted_data.data != decrypted_data}")

            # replace the encrypted data with the decrypted data in the buffer
            block_data.set(decrypted_data, frame_start)

        pos += iv_size
        segment["frames"].append(frame_info)
        frame_start = frame_end

    print(f"Parsed segment with {len(segment['frames'])} frames")
    return segment


def u(block_data: Buffer, offset, key_id, _, format_id):
    # read uint32 at offset
    size = block_data.readUInt32BE(offset)
    # box type as ascii string
    boxType = block_data.toString("ascii", offset + 4, offset + 8)
    box = {"boxType": "BOX", "start": offset, "size": size, "type": boxType}

    if boxType != "uuid":
        return box

    uuid = block_data.toString("hex", offset + 8, offset + 24)

    extended_box = {**box, "boxType": "EXTENDED_BOX", "uuid": uuid}

    if uuid == QBZ_INIT_UUID:
        print("parsing init box")
        return parse_init_box(extended_box, block_data, offset, _, format_id)
    elif uuid == QBZ_SEGMENT_UUID:
        print("parsing segment box")
        return parse_segment_box(extended_box, block_data, offset, key_id)

    return extended_box


def default(block_data: Buffer, key_id, _, format_id):
    n = []
    offset = 0
    while offset < block_data.length:
        result = u(block_data, offset, key_id, _, format_id)
        offset += result["size"]
        n.append(result)

    return n


if __name__ == "__main__":
    # key id of the track, can be found either in the init segment, or the /file/url api response
    # TODO: instead of having to specify this, we should extract it from the init segment
    key_id = "fcf3d1a69a6ecdee9548d81976030c0d"

    with open("decrypted.flac", "ab") as df:
        with open(f"./merged.flac", "rb") as f:
            segment_data = f.read()
            buffer = Buffer(segment_data)
            result = default(buffer, key_id, None, 7)
            df.write(buffer.data)
