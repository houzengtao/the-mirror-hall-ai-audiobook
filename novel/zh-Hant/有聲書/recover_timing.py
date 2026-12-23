import hashlib
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

V1L3 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0]
V2L3 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0]
SR = {3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000]}


def frames(data: bytes):
    i = 0
    if data[:3] == b"ID3":
        size = (data[6] << 21) | (data[7] << 14) | (data[8] << 7) | data[9]
        i = 10 + size
    out = []
    n = len(data)
    while i + 4 <= n:
        if data[i] != 0xFF or (data[i + 1] & 0xE0) != 0xE0:
            i += 1
            continue
        h = data[i:i + 4]
        ver = (h[1] >> 3) & 3
        layer = (h[1] >> 1) & 3
        if layer != 1 or ver == 1:
            i += 1
            continue
        br_idx = (h[2] >> 4) & 0xF
        sr_idx = (h[2] >> 2) & 3
        pad = (h[2] >> 1) & 1
        if br_idx == 0 or br_idx == 15 or sr_idx == 3:
            i += 1
            continue
        br = (V1L3 if ver == 3 else V2L3)[br_idx] * 1000
        sr = SR[ver][sr_idx]
        length = (144 * br // sr + pad) if ver == 3 else (72 * br // sr + pad)
        if length <= 4 or i + length > n:
            i += 1
            continue
        out.append((i, length, data[i:i + length]))
        i += length
    return out


def make_silence(seconds, path):
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
         "-t", str(seconds), "-c:a", "libmp3lame", "-b:a", "48k", str(path)],
        check=True,
    )


def signatures():
    tmp = Path(tempfile.gettempdir())
    out = {}
    for sec in (0.25, 0.9):
        p = tmp / f"sig_{sec}.mp3"
        make_silence(sec, p)
        fs = frames(p.read_bytes())
        hs = [hashlib.md5(f[2]).hexdigest() for f in fs]
        # 第一個是 Xing/Info，concat 後被丟掉；第二個是靜音起點；最後一個是結尾
        out[sec] = {"marker": hs[1], "mid": hs[2], "end": hs[-1]}
    return out


def recover(path: Path, sig):
    data = path.read_bytes()
    fs = frames(data)
    hs = [hashlib.md5(f[2]).hexdigest() for f in fs]
    marker = sig[0.25]["marker"]
    mid = sig[0.25]["mid"]
    end = sig[0.25]["end"]
    marks = [i for i, h in enumerate(hs) if h == marker]
    gaps = []
    for m in marks:
        k = 0
        j = m + 1
        while j < len(hs) and hs[j] == mid:
            k += 1
            j += 1
        gaps.append((m, k, hs[j] if j < len(hs) else None))
    return fs, marks, gaps


def main():
    sig = signatures()
    print("sig", {k: {kk: vv[:8] for kk, vv in v.items()} for k, v in sig.items()})
    p = Path("有聲書/第三回_多聲版.mp3")
    fs, marks, gaps = recover(p, sig)
    print(p.name, "frames", len(fs), "dur", len(fs) * 0.024, "markers", len(marks))
    from collections import Counter
    print("gap run lengths", Counter(k for _, k, _ in gaps))
    for m, k, e in gaps[:10]:
        print(m, k, "next", (e or "")[:8], "time", round(m * 0.024, 3))


if __name__ == "__main__":
    main()
