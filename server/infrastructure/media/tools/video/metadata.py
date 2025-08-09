import json
import os
import subprocess
from typing import Annotated

from pydantic import BaseModel, Field, field_validator

from infrastructure.media.tools.image.hashing import get_sha1


class VideoMetadata(BaseModel):
    sha1: Annotated[str, Field(..., min_length=1)]
    file_size: Annotated[int, Field(..., gt=0)]
    file_name: Annotated[str, Field(..., min_length=1)]
    extension: Annotated[str, Field(..., min_length=1)]
    width: Annotated[int, Field(..., gt=0)]
    height: Annotated[int, Field(..., gt=0)]
    duration: Annotated[float, Field(..., gt=0.0)]
    frame_rate: Annotated[float, Field(..., gt=0.0)]
    frame_count: Annotated[int, Field(..., gt=0)]
    bitrate: Annotated[int, Field(..., gt=0)]
    codec: Annotated[str, Field(..., min_length=1)]
    container_format: Annotated[str, Field(..., min_length=1)]

    @field_validator("extension")
    @classmethod
    def normalize_extension(cls, v: str) -> str:
        return v.lower()


def get_video_metadata(file_path: str) -> VideoMetadata:
    cmd = [
        "ffprobe",
        "-v",
        "quiet",
        "-select_streams",
        "v:0",
        "-show_entries",
        "format=duration,bit_rate,format_name,size",
        "-show_entries",
        "stream=width,height,codec_name,r_frame_rate,avg_frame_rate,nb_frames",
        "-of",
        "json",
        file_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(result.stdout)

    video_stream = data["streams"][0]

    if not video_stream:
        raise ValueError("No video stream found")

    format_data = data.get("format", {})
    if not format_data:
        raise ValueError("No format data found")

    return VideoMetadata(
        sha1=get_sha1(file_path),
        frame_rate=parse_frame_rate(video_stream),
        file_size=os.path.getsize(file_path),
        file_name=os.path.basename(file_path),
        extension=os.path.splitext(file_path)[1].lower(),
        width=int(video_stream.get("width", 0)),
        height=int(video_stream.get("height", 0)),
        duration=float(format_data.get("duration", 0.0)),
        bitrate=int(format_data.get("bit_rate", 0)),
        frame_count=int(video_stream.get("nb_frames", 0)),
        container_format=format_data.get("format_name"),
        codec=video_stream.get("codec_name"),
    )


def parse_frame_rate(video_stream: dict) -> float:
    avg_frame_rate = video_stream.get("avg_frame_rate")
    if avg_frame_rate and "/" in avg_frame_rate:
        num, denom = map(int, avg_frame_rate.split("/"))
        if denom == 0:
            raise ValueError("Invalid avg_frame_rate denominator")
        return num / denom

    # 退而求其次，用 r_frame_rate 但要警告
    r_frame_rate = video_stream.get("r_frame_rate")
    if r_frame_rate and "/" in r_frame_rate:
        num, denom = map(int, r_frame_rate.split("/"))
        if denom == 0:
            raise ValueError("Invalid r_frame_rate denominator")
        frame_rate = num / denom
        if frame_rate > 120:
            # 可能是timebase，非fps
            print(f"Warning: suspicious high frame rate {frame_rate}, likely timebase")
        return frame_rate

    raise ValueError("No valid frame rate found")
