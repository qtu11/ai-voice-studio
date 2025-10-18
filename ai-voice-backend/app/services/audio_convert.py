from pathlib import Path
import shutil

try:
    from pydub import AudioSegment  # type: ignore
    HAS_PYDUB = True
except Exception:
    HAS_PYDUB = False


def convert_audio(input_wav: str, output_path: str, fmt: str) -> str:
    fmt = (fmt or "mp3").lower()
    src = Path(input_wav)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Nếu thiếu pydub/ffmpeg, fallback: giữ nguyên WAV
    if not HAS_PYDUB:
        # Trả luôn file WAV gốc để hệ thống vẫn hoạt động
        return str(src)

    # Có pydub: thực hiện convert
    try:
        audio = AudioSegment.from_wav(str(src))
        if fmt not in {"mp3", "ogg", "flac", "wav"}:
            fmt = "mp3"
        target = out.with_suffix(f".{fmt}")
        audio.export(str(target), format=fmt)
        return str(target)
    except Exception:
        # Fallback cuối: copy WAV sang đích (đuôi .wav)
        target = out.with_suffix(".wav")
        shutil.copyfile(str(src), str(target))
        return str(target)
