"""Generate a test video file using imageio-ffmpeg."""

import subprocess
from pathlib import Path

import imageio_ffmpeg
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create a test video file for chunked upload testing."

    def add_arguments(self, parser):
        parser.add_argument("--output", default="test_video.mp4")
        parser.add_argument("--duration", type=int, default=5)
        parser.add_argument("--size", default="640x360")
        parser.add_argument("--bitrate", default="500k",
                            help="Higher bitrate = bigger file = more chunks.")

    def handle(self, *args, **options):
        output = options["output"]
        duration = options["duration"]
        size = options["size"]
        bitrate = options["bitrate"]

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        cmd = [
            ffmpeg,
            "-y",
            "-f", "lavfi", "-i", f"testsrc=duration={duration}:size={size}:rate=24",
            "-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-b:v", bitrate,
            "-c:a", "aac",
            "-b:a", "96k",
            "-t", str(duration),
            output,
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        path = Path(output).resolve()
        size_mb = path.stat().st_size / (1024 * 1024)
        self.stdout.write(self.style.SUCCESS(f"Created {path} ({size_mb:.2f} MB)"))
