// Rennart_Save_Audio.js
// Добавляет на ноду "Rennart Save Audio" штатный аудиоплеер ComfyUI
// (play / слайдер / громкость — нативный <audio controls>).
//
// Зачем: встроенное расширение фронтенда Comfy.AudioWidget подмешивает
// виджет audioUI только нодам из захардкоженного списка классов
// (LoadAudio, SaveAudio, SaveAudioMP3, SaveAudioOpus, SaveAudioAdvanced,
// PreviewAudio). Здесь мы делаем то же самое для нашего класса.
// Сам тип виджета AUDIO_UI и его логика (onExecuted -> src плеера)
// регистрируются ядром глобально — мы лишь добавляем вход в схему ноды.
//
// Файл и путь: ComfyUI/custom_nodes/ComfyUI-Rennart/web/js/Rennart_Save_Audio.js

import { app } from "../../../scripts/app.js";

app.registerExtension({
    name: "Rennart.SaveAudioPlayer",

    beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== "Rennart Save Audio") return;

        const input = (nodeData.input ??= {});
        const required = (input.required ??= {});
        required.audioUI = ["AUDIO_UI", {}];
    },
});
