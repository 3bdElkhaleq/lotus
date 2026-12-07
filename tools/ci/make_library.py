"""Build the test music library used for the emulator screenshots."""
import os
import re
import subprocess
import sys

TRACKS = [
    ("505", "Arctic Monkeys", "Favourite Worst Nightmare", "06-fwn.jpg", [
        "[00:00.00]I am going back to the place I know",
        "[00:06.40]Four walls and a borrowed bed",
        "[00:13.20]Seven hours on the motorway",
        "[00:20.00]With your voice inside my head",
        "[00:26.80]And I would do it all again",
        "[00:33.60]Just to hear you say my name",
        "[00:40.40]Nothing here has changed at all",
    ]),
    ("R U Mine?", "Arctic Monkeys", "AM", "06-fwn.jpg", [
        "[00:00.00]I am a puppet on a string",
        "[00:07.00]Tracing circles in the dark",
        "[00:14.00]Every road leads back to you",
        "[00:21.00]Every light is just a spark",
        "[00:28.00]Tell me what you want to hear",
        "[00:35.00]I will say it either way",
    ]),
    ("Cicada", "Good Kid", "Mimi's Delivery Service", "01-mimis.jpg", [
        "[00:00.00]Morning light on the kitchen floor",
        "[00:06.20]I keep the kettle on for you",
        "[00:12.40]Every window open wide",
        "[00:18.60]Let the summer walk inside",
        "[00:24.80]And the radio plays low",
        "[00:31.00]Half a song we used to know",
        "[00:37.20]I am in no hurry now",
    ]),
    ("Sober", "P!nk", "Greatest Hits", "02-greatest.jpg", [
        "[00:00.00]I woke up in a quiet room",
        "[00:07.10]Counted all the things I said",
        "[00:14.30]Left the porch light burning low",
        "[00:21.50]Just in case you came back home",
        "[00:28.70]Nothing here is heavy now",
    ]),
    ("Need You Now", "Lady A", "Need You Now", "03-needyou.jpg", [
        "[00:00.00]It is a quarter after one",
        "[00:08.00]And the city will not sleep",
        "[00:16.00]I could call but I know better",
        "[00:24.00]Still I keep the phone in reach",
        "[00:32.00]Just to hear the line connect",
    ]),
    ("Wall of Lies", "Flyleaf", "Memento Mori", "04-memento.jpg", [
        "[00:00.00]You built it brick by brick",
        "[00:09.00]Painted over every crack",
        "[00:18.00]I can hear the mortar giving",
        "[00:27.00]I can see the light come through",
        "[00:36.00]Every wall comes down at last",
    ]),
    ("I'm Yours", "Alessia Cara", "Know-It-All", "05-knowitall.jpg", [
        "[00:00.00]No map and no direction",
        "[00:07.50]Just the sound of my own feet",
        "[00:15.00]You can find me in the morning",
        "[00:22.50]Somewhere off the easy street",
        "[00:30.00]I am in no hurry now",
    ]),
    ("River", "Alessia Cara", "Know-It-All", "05-knowitall.jpg", [
        "[00:00.00]Take me to the water",
        "[00:08.00]Where the current knows my name",
        "[00:16.00]I have carried this for miles",
        "[00:24.00]I am ready to let go",
        "[00:32.00]Let it carry me away",
    ]),
]


def fix_uslt(path):
    """ffmpeg parks the lyrics in a TXXX frame whose description is the literal
    string "USLT", so tag readers (jaudiotagger, the one the app uses) never see
    a lyrics field. Turn that frame into a real USLT frame: same payload shape
    (<encoding><description>0x00<text>), so only the frame id and the four
    description bytes change and no sizes move."""
    data = bytearray(open(path, "rb").read())
    if data[:3] != b"ID3":
        return
    version = data[3]

    def syncsafe(b):
        return ((b[0] & 0x7F) << 21) | ((b[1] & 0x7F) << 14) | ((b[2] & 0x7F) << 7) | (b[3] & 0x7F)

    tag_end = 10 + syncsafe(data[6:10])
    pos = 10
    while pos + 10 <= tag_end:
        fid = bytes(data[pos:pos + 4])
        if fid == b"\x00\x00\x00\x00":
            return
        size = syncsafe(data[pos + 4:pos + 8]) if version == 4 else int.from_bytes(data[pos + 4:pos + 8], "big")
        payload = data[pos + 10:pos + 10 + size]
        if fid == b"TXXX" and payload[1:5] == b"USLT":
            data[pos:pos + 4] = b"USLT"
            # "USLT" is four bytes, the language code is three: keep the frame
            # length identical by turning the spare byte into a one-space
            # content descriptor (" " + the existing 0x00 terminator).
            data[pos + 11:pos + 15] = b"eng "
            open(path, "wb").write(data)
            return
        pos += 10 + size


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/tmp/music"
    here = os.path.dirname(os.path.abspath(__file__))
    covers = os.path.join(here, "covers")
    os.makedirs(out_dir, exist_ok=True)
    for i, (title, artist, album, cover, lines) in enumerate(TRACKS, start=1):
        # The emulator SD card rejects ? : * and friends in filenames.
        stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", "%02d - %s" % (i, title)).strip()
        mp3 = os.path.join(out_dir, stem + ".mp3")
        lrc = os.path.join(out_dir, stem + ".lrc")
        with open(lrc, "w") as f:
            f.write("\n".join(["[ar:%s]" % artist, "[ti:%s]" % title] + lines) + "\n")
        lyrics = "\n".join(lines)
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "sine=frequency=%d:duration=52" % (240 + i * 45),
            "-i", os.path.join(covers, cover),
            "-map", "0:a", "-map", "1:v",
            "-c:a", "libmp3lame", "-b:a", "192k", "-c:v", "copy",
            "-id3v2_version", "4",
            "-metadata", "title=%s" % title,
            "-metadata", "artist=%s" % artist,
            "-metadata", "album=%s" % album,
            "-metadata", "track=%d" % i,
            "-metadata", "date=2024",
            "-metadata", "genre=Indie",
            "-metadata", "lyrics=%s" % lyrics,
            "-metadata:s:v", "title=Album cover",
            "-metadata:s:v", "comment=Cover (front)",
            mp3,
        ]
        subprocess.run(cmd, check=True)
        fix_uslt(mp3)
        print("wrote", mp3)


if __name__ == "__main__":
    main()
