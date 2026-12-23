# -*- coding: utf-8 -*-
"""Render annotated scripts into chapter MP3s with exact segment timing."""

import argparse
import asyncio
import json
import os
import shutil
import sys
from pathlib import Path

import edge_tts

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402


async def synth_one(text, cfg_voice, out, sem):
    async with sem:
        for attempt in range(7):
            try:
                comm = edge_tts.Communicate(
                    text, cfg_voice["voice"], rate=cfg_voice["rate"], pitch=cfg_voice["pitch"]
                )
                await comm.save(str(out))
                await asyncio.sleep(0.12)
                if out.exists() and out.stat().st_size > 0:
                    return
            except Exception as exc:
                if attempt == 6:
                    raise RuntimeError(f"TTS failed: {cfg_voice['label']} {text[:60]!r}") from exc
                await asyncio.sleep(2.5 + 2.5 * attempt)
            await asyncio.sleep(2.5 + 2.5 * attempt)


async def synth_all(jobs, sem_size):
    sem = asyncio.Semaphore(sem_size)
    await asyncio.gather(*(synth_one(t, v, o, sem) for t, v, o in jobs))


def render(cfg, script, out, mode, track, keep_temp=False, max_segments=None):
    segs = c.parse_script(script, cfg)
    if max_segments:
        segs = segs[:max_segments]
        if segs:
            segs[-1]["gap"] = c.gap(cfg, "last", 0.8)

    narrator = cfg["voices"]["n"]
    tmp = out.parent / f"_{out.stem}_seg"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)

    jobs = []
    for i, seg in enumerate(segs):
        voice = narrator if mode == "single" else cfg["voices"][seg["s"]]
        jobs.append((seg["t"], voice, tmp / f"{i:04d}.mp3"))
    sem_size = int(os.environ.get("TTS_CONCURRENCY", "6" if mode == "multi" else "4"))
    asyncio.run(synth_all(jobs, sem_size))

    # MP3-to-MP3 concatenation accumulates encoder padding and drifts the
    # subtitle track by seconds; decode to WAV and concatenate at frame level.
    for i in range(len(segs)):
        c.to_wav(tmp / f"{i:04d}.mp3", tmp / f"{i:04d}.wav")

    sil = {}
    items = []
    timings = []
    t = 0.0
    for i, seg in enumerate(segs):
        wav = tmp / f"{i:04d}.wav"
        dur = c.wav_duration(wav)
        voice = narrator if mode == "single" else cfg["voices"][seg["s"]]
        timings.append(
            {
                "i": i,
                "code": seg["s"] if mode == "multi" else "n",
                "speaker": voice["label"],
                "voice": voice["voice"],
                "text": c.display_text(seg),
                "tts_text": seg["t"],
                "start": round(t, 3),
                "end": round(t + dur, 3),
                "gap": seg["gap"],
            }
        )
        t += dur + seg["gap"]
        ms = int(round(seg["gap"] * 1000))
        if ms not in sil:
            silence = tmp / f"_sil{ms}.wav"
            c.silence_wav(silence, seg["gap"])
            sil[ms] = silence
        items.append(wav)
        items.append(sil[ms])

    final = tmp / "final.wav"
    c.concat_wavs(items, final)
    out.parent.mkdir(parents=True, exist_ok=True)
    c.encode_mp3(final, out)

    spoken = script_title(script, cfg)
    c.add_id3(out, cfg, mode, spoken, track)

    timing_path = out.parent / f"timings_{mode}_{out.stem}.json"
    timing_path.write_text(
        json.dumps({"title": spoken, "mode": mode, "segments": timings}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    if not keep_temp:
        shutil.rmtree(tmp)
    return len(segs), t, timing_path


def script_title(script, cfg):
    first = script.read_text(encoding="utf-8").splitlines()[0].strip()
    if first.startswith("TITLE|"):
        return first.split("|", 1)[1].strip().rstrip(".")
    prefix = cfg["book_title"].rstrip(".") + ". "
    return first[len(prefix) :].rstrip(".") if first.startswith(prefix) else first


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--chapter", default="all", help="章號如 03，或 all")
    ap.add_argument("--mode", choices=["multi", "single", "both"], default="both")
    ap.add_argument("--force", action="store_true", help="重做已存在的音檔")
    ap.add_argument("--keep-temp", action="store_true")
    ap.add_argument("--max-segments", type=int, help="除錯用：只合成前 N 段")
    args = ap.parse_args()

    cfg = c.load_project(args.project)
    wanted = None if args.chapter == "all" else args.chapter.zfill(2)
    modes = ["multi", "single"] if args.mode == "both" else [args.mode]

    todo = []
    for mode in modes:
        for path in sorted(cfg["scripts_dir"].glob(f"{mode}_*.txt")):
            index = re_index(path.name, mode)
            if wanted and index != wanted:
                continue
            chapter = next((p for p in c.chapter_files(cfg) if p.stem.startswith(index + "_")), None)
            if chapter is None:
                print(f"SKIP {path.name}: 沒有對應章節 {index}_*.md")
                continue
            out = c.audio_path(cfg, mode, chapter)
            if out.exists() and out.stat().st_size > 10_000 and not args.force:
                print(f"exists {out.name}（--force 可重做）")
                continue
            todo.append((mode, path, out, index))

    if not todo:
        print("沒有要合成的章節")
        return

    for mode, script, out, index in todo:
        print(f"render {mode} {script.name} -> {out}")
        n, secs, timing = render(cfg, script, out, mode, track=index, keep_temp=args.keep_temp,
                                 max_segments=args.max_segments)
        print(f"  segments {n} | audio {secs / 60:.1f} min | timings {timing.name}")
    print(f"done {len(todo)} 章")


def re_index(name, mode):
    return name[len(mode) + 1 : len(mode) + 3]


if __name__ == "__main__":
    main()
