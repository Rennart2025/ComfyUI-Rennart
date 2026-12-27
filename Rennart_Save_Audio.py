"""Rennart Save Audio node for ComfyUI.

Аналог штатной Save Audio (Advanced), расширенный пользовательскими
тегами. Текстовые поля — строковые виджеты (как filename_prefix):
пустые — в файл ничего не пишется; при необходимости любое поле
конвертируется в подключаемый вход (правый клик → "Convert to input").

  - comment: пишется в НАСТОЯЩЕЕ стандартное поле через mutagen
    (ID3 COMM для mp3, Vorbis COMMENT для flac/opus).
    PyAV/ffmpeg так не умеет: ffmpeg пишет comment в TXXX (mp3) или
    DESCRIPTION (vorbis). Если mutagen не установлен — откат на поведение
    ffmpeg + предупреждение в консоль.
  - title / artist / album / genre: пишутся напрямую через PyAV,
    ffmpeg сам маппит их в стандартные фреймы (TIT2/TPE1/TALB/TCON).
  - create_dated_subfolder: подпапка с датой ГГГГ-ММ-ДД внутри output
    (как у 💾Rennart Save Image 16bit);
  - saved_dir: текстовый выход с папкой, куда были сохранены файлы;
  - форматы и качество — как у оригинала (mp3 V0,128k,320k / flac / opus 64k-320k),
    по умолчанию mp3;
  - workflow (prompt + extra_pnginfo) вшивается в метаданные, как у оригинала;
  - сквозного выхода audio нет.

Сохранение реализовано поверх PyAV (как AudioSaveHelper в comfy_api) —
штатный хелпер переиспользовать нельзя: он не принимает произвольные
поля метаданных.

Зависимость: mutagen (см. requirements.txt).

Файл и путь: ComfyUI/custom_nodes/ComfyUI-Rennart/Rennart_Save_Audio.py
Категория: Rennart/Audio
"""

import os
import json
from datetime import datetime
from io import BytesIO

import av
import folder_paths
import comfy.audio
from comfy_api.latest import io, ui
from comfy.cli_args import args

try:
    from mutagen.id3 import ID3, COMM
    from mutagen.flac import FLAC
    from mutagen.oggopus import OggOpus
    HAS_MUTAGEN = True
except ImportError:
    HAS_MUTAGEN = False

_OPUS_RATES = [8000, 12000, 16000, 24000, 48000]
_MUTAGEN_WARNED = False


def _embed_comment(path: str, file_format: str, text: str) -> bool:
    """Пишет comment в стандартное поле файла через mutagen.

    mp3  -> ID3v2 фрейм COMM
    flac -> Vorbis-поле COMMENT
    opus -> Vorbis-поле COMMENT
    """
    try:
        if file_format == "mp3":
            try:
                tags = ID3(path)
            except Exception:
                tags = ID3()
            tags.delall("COMM")  # не плодим дубликаты
            tags.add(COMM(encoding=3, lang="eng", desc="", text=[text]))
            tags.save(path)
        elif file_format == "flac":
            audio_file = FLAC(path)
            audio_file["comment"] = text
            audio_file.save()
        elif file_format == "opus":
            audio_file = OggOpus(path)
            audio_file["comment"] = text
            audio_file.save()
        else:
            return False
        return True
    except Exception as e:
        print(f"[Rennart Save Audio] ⚠️ mutagen failed to embed comment into {path}: {e}")
        return False


class Rennart_SaveAudio(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="Rennart Save Audio",
            display_name="🎵 Rennart Save Audio",
            category="Rennart/Audio",
            description="Saves the input audio to your ComfyUI output directory. "
                        "Text widgets are written into standard metadata fields "
                        "(comment via mutagen -> ID3 COMM / Vorbis COMMENT). "
                        "Empty field = not written; any field can be converted "
                        "to an input socket (right-click on the widget).",
            inputs=[
                io.Audio.Input("audio", tooltip="The audio to save."),
                io.String.Input(
                    "filename_prefix",
                    default="audio/Rennart",
                    tooltip=("The prefix for the file to save. May include formatting tokens such as %date:yyyy-MM-dd%."),
                ),
                io.Boolean.Input(
                    "create_dated_subfolder",
                    default=True,
                    extra_dict={"label_on": "ON", "label_off": "OFF"},
                    tooltip="Create YYYY-MM-DD subfolder inside the output directory.",
                ),
                io.DynamicCombo.Input(
                    "format",
                    options=[
                        io.DynamicCombo.Option("mp3", [
                            io.Combo.Input("quality", options=["V0", "128k", "320k"], default="V0"),
                        ]),
                        io.DynamicCombo.Option("flac", []),
                        io.DynamicCombo.Option("opus", [
                            io.Combo.Input("quality", options=["64k", "96k", "128k", "192k", "320k"], default="128k"),
                        ]),
                    ],
                    tooltip="The file format in which to save the audio.",
                ),
                io.String.Input(
                    "comment",
                    optional=True,
                    default="",
                    multiline=True,
                    tooltip="Embedded into the file's standard comment field "
                            "(ID3 COMM / Vorbis COMMENT, requires mutagen). "
                            "Empty = not written. Can be converted to input.",
                ),
                io.String.Input("title", optional=True, default="",
                                tooltip="Standard title field (TIT2). Empty = not written."),
                io.String.Input("artist", optional=True, default="",
                                tooltip="Standard artist field (TPE1). Empty = not written."),
                io.String.Input("album", optional=True, default="",
                                tooltip="Standard album field (TALB). Empty = not written."),
                io.String.Input("genre", optional=True, default="",
                                tooltip="Standard genre field (TCON). Empty = not written."),
            ],
            hidden=[io.Hidden.prompt, io.Hidden.extra_pnginfo],
            is_output_node=True,
            outputs=[
                io.String.Output("saved_dir"),
            ],
        )

    @classmethod
    def execute(cls, audio, filename_prefix: str, create_dated_subfolder: bool,
                format: dict, comment: str = "", title: str = "", artist: str = "",
                album: str = "", genre: str = "") -> io.NodeOutput:
        global _MUTAGEN_WARNED

        if audio is None:
            raise ValueError("Rennart Save Audio: input audio is None (source may have no audio track).")

        file_format = format.get("format", "mp3")
        quality = format.get("quality", "V0")

        output_dir = folder_paths.get_output_directory()
        date_part = ""
        if create_dated_subfolder:
            date_part = datetime.now().strftime("%Y-%m-%d")
            output_dir = os.path.join(output_dir, date_part)
            os.makedirs(output_dir, exist_ok=True)

        full_output_folder, filename, counter, subfolder, _ = folder_paths.get_save_image_path(
            filename_prefix, output_dir
        )

        # Подпапка для UI-плеера отсчитывается от корня output
        # (датированная часть + подпапка из filename_prefix).
        ui_subfolder = os.path.join(date_part, subfolder) if subfolder else date_part
        ui_subfolder = ui_subfolder.replace(os.sep, "/")

        # --- Метаданные: workflow (как у оригинала) + стандартные поля ---
        metadata = {}
        if not args.disable_metadata:
            if cls.hidden.prompt is not None:
                metadata["prompt"] = json.dumps(cls.hidden.prompt)
            if cls.hidden.extra_pnginfo is not None:
                for x in cls.hidden.extra_pnginfo:
                    metadata[x] = json.dumps(cls.hidden.extra_pnginfo[x])

        # Стандартные поля ffmpeg маппит в настоящие фреймы сам
        # (title->TIT2, artist->TPE1, album->TALB, genre->TCON).
        for key, value in (("title", title), ("artist", artist),
                           ("album", album), ("genre", genre)):
            text = (value or "").strip()
            if text:
                metadata[key] = text

        comment_text = (comment or "").strip()

        # comment через PyAV ушёл бы в TXXX/DESCRIPTION — пишем его
        # пост-проходом mutagen'ом в настоящее поле. Без mutagen — откат.
        embed_comment_with_mutagen = bool(comment_text) and HAS_MUTAGEN
        if comment_text and not HAS_MUTAGEN:
            metadata["comment"] = comment_text
            if not _MUTAGEN_WARNED:
                print("[Rennart Save Audio] ⚠️ mutagen is not installed — comment will be written "
                      "as a custom field (TXXX/DESCRIPTION) instead of the standard comment field. "
                      "Install it: pip install mutagen")
                _MUTAGEN_WARNED = True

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

            # Настоящее поле comment — пост-проходом mutagen (поверх готового файла;
            # существующие теги, включая workflow, сохраняются).
            if embed_comment_with_mutagen:
                _embed_comment(output_path, file_format, comment_text)

            results.append(ui.SavedResult(file, ui_subfolder, io.FolderType.output))
            counter += 1

        return io.NodeOutput(full_output_folder, ui=ui.SavedAudios(results))


NODE_CLASS_MAPPINGS = {
    "Rennart Save Audio": Rennart_SaveAudio,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Rennart Save Audio": "🎵 Rennart Save Audio",
}
