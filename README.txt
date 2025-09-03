Qobuz reverse engineering shit

Qobuz seems to have different "profiles" for track urls, i've seen 'sec-1' and 'raw'. 'sec-1' is segmented and encrypted, while 'raw' is the full track with no encryption applied. unknown if theres any difference

rough overview:
- session start returns "infos"
- session "infos" is used to derive a session key
- session key is used to decrypt track key

the segments contain one of 2 types of UUID boxes, used to specify an INIT box and a SEGMENT box.

INIT boxes contains information on the track id, file id, sample rate, bits per sample, channel count, sample count, key id, and segment count
SEGMENT boxes contain the iv and frame data

we can concat all the segments together in a binary merge, and the resulting file is playable, however every other frame is encrypted which results in a "stuttering" effect.


idk, whatever. mission accomplished