"""공모전 연습 원고를 오프라인 한국어 음성으로 변환하고 구간별로 검사한다."""

import argparse
import csv
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
import wave
from array import array
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
RATE = 48_000
SETS = {"planb": (10, 102), "040": (13, 117), "042": (13, 117)}
READINGS = {
    "1월 7일": "일월 칠일",
    "1월 14일": "일월 십사일",
    "오후 6시": "오후 여섯 시",
    "0건": "영 건",
    "2건": "두 건",
    "5건": "다섯 건",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(candidate):
    count, finish = SETS[candidate]
    path = SOURCE / f"{candidate}.csv"
    require(not path.is_symlink() and path.stat().st_size < 8192, "원고 파일을 확인하세요.")
    rows = []
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        require(next(reader) == ["시작(초)", "종료(초)", "화면", "내레이션"], "열 이름 오류")
        previous = 0
        for start, end, scene, text in reader:
            a, b = int(start), int(end)
            require(previous <= a < b <= finish and 4 <= b - a <= 15, "편집표 시각 오류")
            require(re.fullmatch(r"[가-힣0-9 ]{1,30}", scene), "화면 이름 오류")
            for term, reading in READINGS.items():
                text = text.replace(term, reading)
            require(re.fullmatch(r"[가-힣 .,?]{10,125}", text), "낭독용 한글 원고를 확인하세요.")
            rows.append((a, b, text))
            previous = b
    require(len(rows) == count and rows[0][0] == 0 and previous == finish, "원고 수와 길이 오류")
    return rows


def run(args, data=None):
    return subprocess.run(args, input=data, stdout=subprocess.PIPE, check=True, timeout=30).stdout


def probe(samples):
    require(len(samples) > RATE // 4, "음성이 너무 짧습니다.")
    peak = max(map(abs, samples))
    rms = math.sqrt(sum(x * x for x in samples) / len(samples))
    require(peak > 500 and rms > 70, "무음이거나 신호가 너무 작습니다.")
    return peak, rms


def render(text, seconds):
    limit = seconds * RATE
    target = limit - RATE // 4
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "line.wav"
        for speed in (155, 185, 220, 255):
            run(
                [
                    "espeak-ng",
                    "-v",
                    "ko",
                    "-b",
                    "1",
                    "-s",
                    str(speed),
                    "-a",
                    "85",
                    "-w",
                    str(source),
                    "--stdin",
                ],
                (text + "\n").encode(),
            )
            with wave.open(str(source)) as f:
                duration = f.getnframes() / f.getframerate()
            require(0.25 < duration <= 60, "합성 음성 길이 오류")
            tempo = max(1.0, duration * RATE / target)
            if tempo <= 1.22 or speed == 255:
                break
        require(tempo <= 1.65, "안전한 속도로 읽을 수 없으므로 원고를 줄이세요.")
        raw = run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-i",
                str(source),
                "-vn",
                "-af",
                f"aresample={RATE},atempo={tempo:.6f}",
                "-ac",
                "1",
                "-ar",
                str(RATE),
                "-f",
                "s16le",
                "pipe:1",
            ]
        )
    speech = array("h", raw)
    peak, _ = probe(speech)
    lead = RATE // 20
    require(lead + len(speech) <= limit, "음성이 구간을 넘었습니다. 끝부분은 자르지 않습니다.")
    gain = min(8.0, 23197 / peak)
    pcm = array("h", [0]) * lead
    pcm.extend(round(v * gain) for v in speech)
    pcm.extend(array("h", [0]) * (limit - len(pcm)))
    return pcm.tobytes(), speed, round(tempo, 6)


def save(path, pcm, seconds):
    require(len(pcm) == seconds * RATE * 2, "표본 수 오류")
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", ""))
        f.writeframes(pcm)
    with wave.open(str(path)) as f:
        require(
            (f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes())
            == (1, 2, RATE, seconds * RATE),
            "저장한 WAV 형식 오류",
        )
        decoded = f.readframes(f.getnframes())
    require(decoded == pcm, "음성 데이터가 손상됐습니다.")
    peak, rms = probe(array("h", decoded))
    require(peak <= 23198, "음량 상한 초과")
    return {
        "file": path.name,
        "seconds": seconds,
        "peak": peak,
        "rms": round(rms, 2),
        "sha256": digest(path),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    require(sys.byteorder == "little" and array("h").itemsize == 2, "PCM 바이트 순서 오류")
    scripts = {key: load(key) for key in SETS}
    try:
        probe(array("h", [0]) * RATE)
    except ValueError:
        pass
    else:
        raise ValueError("무음 검사를 통과하면 안 됩니다.")
    print("세 후보의 원고 36개, 시간 구간과 무음 거부 검사 통과")
    if args.check:
        return
    require(args.output is not None, "새 출력 폴더를 지정하세요.")
    voices = run(["espeak-ng", "--voices"]).decode()
    require(any(line.split()[1:2] == ["ko"] for line in voices.splitlines()), "한국어 음성 없음")
    args.output.mkdir(exist_ok=False)
    report = {
        "status": "한국어 합성 낭독 연습본. 운영 실행이나 제출을 증명하지 않습니다.",
        "sample_rate": RATE,
        "channels": 1,
        "sample_bits": 16,
        "candidates": {},
    }
    for candidate, rows in scripts.items():
        folder = args.output / candidate
        folder.mkdir()
        finish = SETS[candidate][1]
        track = bytearray(finish * RATE * 2)
        clips = []
        for n, (start, end, text) in enumerate(rows, 1):
            pcm, speed, tempo = render(text, end - start)
            result = save(folder / f"{n:02d}.wav", pcm, end - start)
            result.update(start=start, end=end, speed=speed, tempo=tempo)
            clips.append(result)
            track[start * RATE * 2 : end * RATE * 2] = pcm
        report["candidates"][candidate] = {
            "script_sha256": digest(SOURCE / f"{candidate}.csv"),
            "clips": clips,
            "timeline": save(folder / "rehearsal.wav", track, finish),
        }
        print(candidate, len(clips), "개 구간 및 전체", finish, "초 음성 검사 통과")
    (args.output / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
