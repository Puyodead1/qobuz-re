"""
handles downloading the segments for a track
"""

import os

import requests

# these values are obtained from the /file/url api endpoint
SEGMENTS = 19
URL = "https://streaming-qobuz-sec.akamaized.net/file?uid=6862598&eid=323072153&fmt=7&fid=249219858&profile=sec-1&s=$SEGMENT$&app_id=304027809&cid=3033348&etsp=1756870811&hmac=s1ibFZETO-8pXRKtR2LngdPPC2g"

for segment in range(SEGMENTS + 1):
    print(f"Downloading segment {segment}")
    segment_url = URL.replace("$SEGMENT$", str(segment))
    response = requests.get(segment_url)
    if response.status_code == 200:
        with open(f"segment-{segment}", "wb") as f:
            f.write(response.content)
    else:
        print(f"Failed to download segment {segment}")


# binary merge segments
with open("merged.flac", "wb") as merged:
    for segment in range(SEGMENTS + 1):
        with open(f"segment-{segment}", "rb") as f:
            merged.write(f.read())

# remove segments
for segment in range(SEGMENTS + 1):
    try:
        os.remove(f"segment-{segment}")
    except OSError as e:
        print(f"Error removing segment-{segment}: {e}")
