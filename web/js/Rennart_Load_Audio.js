// Rennart Load Audio — внедрение виджета audioUI (плеер выбранного файла).
//
// Штатный механизм: расширение ядра Comfy.UploadAudio добавляет на ноду с
// audio_upload виджет AUDIOUPLOAD, который ПРИ СОЗДАНИИ ищет виджет audioUI
// (DOM-элемент <audio>). Но audioUI внедряется расширением Comfy.AudioWidget
// только для жёстко зашитого списка классов — для нашей ноды его нет, и
// AUDIOUPLOAD падает на обращении к undefined.
//
// Второй нюанс — ПОРЯДОК: ядро отрабатывает раньше пользовательских
// расширений и добавляет AUDIOUPLOAD в конец списка required. Виджеты
// создаются в порядке списка, поэтому audioUI обязан стоять РАНЬШЕ
// AUDIOUPLOAD — вставляем его сразу после поля audio.
//
// Файл и путь: ComfyUI/custom_nodes/ComfyUI-Rennart/web/js/Rennart_Load_Audio.js

import { app } from "../../../scripts/app.js";

app.registerExtension({
    name: "Rennart.LoadAudioPlayer",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== "RennartLoadAudio") return;

        const input = nodeData.input || (nodeData.input = {});
        const required = input.required || (input.required = {});

        // Пересобираем required, вставляя audioUI сразу после audio —
        // до AUDIOUPLOAD, который ядро уже добавило в конец списка.
        const rebuilt = {};
        for (const [key, value] of Object.entries(required)) {
            rebuilt[key] = value;
            if (key === "audio") {
                rebuilt.audioUI = ["AUDIO_UI", {}];
            }
        }
        if (!("audioUI" in rebuilt)) {
            rebuilt.audioUI = ["AUDIO_UI", {}];
        }
        input.required = rebuilt;
    },
});
