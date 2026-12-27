"""Rennart Load Audio node for ComfyUI.

Аналог стандартной Load Audio с дополнительными выходами:
  - duration (FLOAT) — длительность в секундах;
  - filename (STRING) — имя файла без расширения (как у 🖼️ Rennart Load Image).

Загрузка повторяет штатную LoadAudio (PyAV: все кадры декодируются,
приводятся к float32 PCM), поддерживаются аудио- и видеофайлы.

Файл и путь: ComfyUI/custom_nodes/ComfyUI-Rennart/Rennart_Load_Audio.py
Категория: Rennart/Audio
"""

import os
import hashlib

import av
import torch
import folder_paths


def _f32_pcm(wav: torch.Tensor) -> torch.Tensor:
    """Приведение аудио к float32 PCM (как в штатной LoadAudio)."""
    if wav.dtype.is_floating_point:
        return wav
    elif wav.dtype == torch.int16:
        return wav.float() / (2 ** 15)
    elif wav.dtype == torch.int32:
        return wav.float() / (2 ** 31)
    raise ValueError(f"Unsupported wav dtype: {wav.dtype}")


def _load(filepath: str) -> tuple[torch.Tensor, int]:
    """Декодирует файл в тензор [channels, samples] + sample rate."""
    with av.open(filepath) as af:
        if not af.streams.audio:
            raise ValueError("No audio stream found in the file.")

        stream = af.streams.audio[0]
        sr = stream.codec_context.sample_rate
        n_channels = stream.channels

        frames = []
        length = 0
        for frame in af.decode(streams=stream.index):
            buf = torch.from_numpy(frame.to_ndarray())
            if buf.shape[0] != n_channels:
                buf = buf.view(-1, n_channels).t()

            frames.append(buf)
            length += buf.shape[1]

        if not frames:
            raise ValueError("No audio frames decoded.")

        wav = torch.cat(frames, dim=1)
        wav = _f32_pcm(wav)
        return wav, sr


class RennartLoadAudio:
    @classmethod
    def INPUT_TYPES(s):
        input_dir = folder_paths.get_input_directory()
        os.makedirs(input_dir, exist_ok=True)
        files = folder_paths.filter_files_content_types(os.listdir(input_dir), ["audio", "video"])
        return {"required": {"audio": (sorted(files), {"audio_upload": True})}}

    CATEGORY = "Rennart/Audio"
    RETURN_TYPES = ("AUDIO", "FLOAT", "STRING")
    RETURN_NAMES = ("audio", "duration", "filename")
    FUNCTION = "load_audio"

    def load_audio(self, audio):
        audio_path = folder_paths.get_annotated_filepath(audio)
        filename, _ = os.path.splitext(os.path.basename(audio_path))

        waveform, sample_rate = _load(audio_path)
        duration = round(waveform.shape[1] / sample_rate, 3)

        output_audio = {"waveform": waveform.unsqueeze(0), "sample_rate": sample_rate}
        return (output_audio, duration, filename)

    @classmethod
    def IS_CHANGED(s, audio):
        audio_path = folder_paths.get_annotated_filepath(audio)
        m = hashlib.sha256()
        with open(audio_path, 'rb') as f:
            m.update(f.read())
        return m.digest().hex()

    @classmethod
    def VALIDATE_INPUTS(s, audio):
        if not folder_paths.exists_annotated_filepath(audio):
            return f"Invalid audio file: {audio}"
        return True


NODE_CLASS_MAPPINGS = {
    "RennartLoadAudio": RennartLoadAudio,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RennartLoadAudio": "🎧 Rennart Load Audio",
}
