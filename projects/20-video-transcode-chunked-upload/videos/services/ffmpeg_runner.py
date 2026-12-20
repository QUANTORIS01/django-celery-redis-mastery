"""FFmpeg wrapper for transcoding via imageio-ffmpeg."""

import subprocess
from pathlib import Path

import imageio_ffmpeg


def get_ffmpeg_exe() -> str:
    """Return path to the bundled FFmpeg binary."""
    return imageio_ffmpeg.get_ffmpeg_exe()


def transcode(input_path: str, output_path: str, height: int) -> None:
    """Transcode input video to `height` using H.264 + AAC."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = get_ffmpeg_exe()
    cmd = [
        ffmpeg,
        "-y",
        "-i", input_path,
        "-vf", f"scale=-2:{height}",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-c:a", "aac",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        tail = (result.stderr or "")[-500:]
        raise RuntimeError(f"FFmpeg failed: {tail}")
