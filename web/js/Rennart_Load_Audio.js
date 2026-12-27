// Rennart Load Audio — внедрение виджета audioUI (плеер выбранного файла).
//
// Штатный механизм: расширение Comfy.UploadAudio добавляет на ноду с
// audio_upload виджет AUDIOUPLOAD, который ищет виджет audioUI для
// проигрывания выбранного файла. Но audioUI внедряется расширением
// Comfy.AudioWidget только для жёстко зашитого списка классов — без этого
// файла AUDIOUPLOAD не находит audioUI и нода падает при создании.
//
// Файл и путь: ComfyUI/custom_nodes/ComfyUI-Rennart/web/js/Rennart_Load_Audio.js

import { app } from "../../../scripts/app.js";

app.registerExtension({
    name: "Rennart.LoadAudioPlayer",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name === "RennartLoadAudio") {
            nodeData.input = nodeData.input || {};
            nodeData.input.required = nodeData.input.required || {};
            nodeData.input.required.audioUI = ["AUDIO_UI", {}];
        }
    },
});
