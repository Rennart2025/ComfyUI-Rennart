"""Rennart Save Audio node for ComfyUI.

Аналог штатной Save Audio (Advanced), но с возможностью записать
произвольный текст в метаданные файла (поле comment / ID3 COMM для mp3,
Vorbis COMMENT для flac/opus).

  - comment — строго входной сокет (force_input), виджета нет;
    не подключён или пустая строка — поле в файл не пишется;
  - форматы и качество — как у оригинала (flac / mp3 V0,128k,320k / opus 64k-320k);
  - workflow (prompt + extra_pnginfo) вшивается в метаданные, как у оригинала;
  - сквозного выхода audio нет.

Сохранение реализовано поверх PyAV (как AudioSaveHelper в comfy_api) —
штатный хелпер переиспользовать нельзя: он не принимает произвольные
поля метаданных.

Файл и путь: ComfyUI/custom_nodes/ComfyUI-Rennart/Rennart_Save_Audio.py
Категория: Rennart/Audio
"""

import os
import json
from io import BytesIO

import av
import folder_paths
import comfy.audio
from comfy_api.latest import io, ui
from comfy.cli_args import args

_OPUS_RATES = [8000, 12000, 16000, 24000, 48000]


class Rennart_SaveAudio(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="Rennart Save Audio",
            display_name="🎵 Rennart Save Audio",
            category="Rennart/Audio",
            description="Saves the input audio to your ComfyUI output directory. "
                        "Text connected to the 'comment' input is written into the file's "
                        "comment metadata (ID3 COMM for mp3, Vorbis COMMENT for flac/opus).",
            inputs=[
                io.Audio.Input("audio", tooltip="The audio to save."),
                io.String.Input(
                    "filename_prefix",
                    default="audio/Rennart",
                    tooltip=("The prefix for the file to save. May include formatting tokens such as %date:yyyy-MM-dd%."),
                ),
                io.DynamicCombo.Input(
                    "format",
                    options=[
                        io.DynamicCombo.Option("flac", []),
                        io.DynamicCombo.Option("mp3", [
                            io.Combo.Input("quality", options=["V0", "128k", "320k"], default="V0"),
                        ]),
                        io.DynamicCombo.Option("opus", [
                            io.Combo.Input("quality", options=["64k", "96k", "128k", "192k", "320k"], default="128k"),
                        ]),
                    ],
                    tooltip="The file format in which to save the audio.",
                ),
                io.String.Input(
                    "comment",
                    optional=True,
                    force_input=True,
                    tooltip="Text to embed into the file's comment metadata. "
                            "Socket only (no widget): connect a STRING output. "
                            "If unconnected or empty, no comment is written.",
                ),
            ],
            hidden=[io.Hidden.prompt, io.Hidden.extra_pnginfo],
            is_output_node=True,
            outputs=[],
        )

    @classmethod
    def execute(cls, audio, filename_prefix: str, format: dict, comment: str = None) -> io.NodeOutput:
        if audio is None:
            raise ValueError("Rennart Save Audio: input audio is None (source may have no audio track).")

        file_format = format.get("format", "flac")
        quality = format.get("quality", "128k")

        full_output_folder, filename, counter, subfolder, _ = folder_paths.get_save_image_path(
            filename_prefix, folder_paths.get_output_directory()
        )

        # --- Метаданные: workflow (как у оригинала) + пользовательский comment ---
        metadata = {}
        if not args.disable_metadata:
            if cls.hidden.prompt is not None:
                metadata["prompt"] = json.dumps(cls.hidden.prompt)
            if cls.hidden.extra_pnginfo is not None:
                for x in cls.hidden.extra_pnginfo:
                    metadata[x] = json.dumps(cls.hidden.extra_pnginfo[x])

        comment_text = (comment or "").strip()
        if comment_text:
            metadata["comment"] = comment_text

        results = []
        for batch_number, waveform in enumerate(audio["waveform"].cpu()):
            filename_with_batch_num = filename.replace("%batch_num%", str(batch_number))
            file = f"{filename_with_batch_num}_{counter:05}.{file_format}"
            output_path = os.path.join(full_output_folder, file)

            sample_rate = audio["sample_rate"]

            # Требования Opus к sample rate (как в AudioSaveHelper)
            if file_format == "opus":
                if sample_rate > 48000:
                    sample_rate = 48000
                elif sample_rate not in _OPUS_RATES:
                    for rate in sorted(_OPUS_RATES):
                        if rate > sample_rate:
                            sample_rate = rate
                            break
                    if sample_rate not in _OPUS_RATES:
                        sample_rate = 48000
                if sample_rate != audio["sample_rate"]:
                    waveform = comfy.audio.resample(waveform, audio["sample_rate"], sample_rate)

            output_buffer = BytesIO()
            output_container = av.open(output_buffer, mode="w", format=file_format)

            for key, value in metadata.items():
                output_container.metadata[key] = value

            layout = "mono" if waveform.shape[0] == 1 else "stereo"
            if file_format == "opus":
                out_stream = output_container.add_stream("libopus", rate=sample_rate, layout=layout)
                bitrates = {"64k": 64000, "96k": 96000, "128k": 128000, "192k": 192000, "320k": 320000}
                if quality in bitrates:
                    out_stream.bit_rate = bitrates[quality]
            elif file_format == "mp3":
                out_stream = output_container.add_stream("libmp3lame", rate=sample_rate, layout=layout)
                if quality == "V0":
                    out_stream.codec_context.qscale = 1
                elif quality == "128k":
                    out_stream.bit_rate = 128000
                elif quality == "320k":
                    out_stream.bit_rate = 320000
            else:  # flac
                out_stream = output_container.add_stream("flac", rate=sample_rate, layout=layout)

            frame = av.AudioFrame.from_ndarray(
                waveform.movedim(0, 1).reshape(1, -1).float().numpy(),
                format="flt",
                layout=layout,
            )
            frame.sample_rate = sample_rate
            frame.pts = 0
            output_container.mux(out_stream.encode(frame))
            output_container.mux(out_stream.encode(None))
            output_container.close()

            output_buffer.seek(0)
            with open(output_path, "wb") as f:
                f.write(output_buffer.getbuffer())

            results.append(ui.SavedResult(file, subfolder, io.FolderType.output))
            counter += 1

        return io.NodeOutput(ui=ui.SavedAudios(results))


NODE_CLASS_MAPPINGS = {
    "Rennart Save Audio": Rennart_SaveAudio,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Rennart Save Audio": "🎵 Rennart Save Audio",
}
