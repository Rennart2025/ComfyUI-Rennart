# ComfyUI-Rennart Custom Nodes for ComfyUI
Set of custom nodes for ComfyUI

## Installation

install on ComfyUI-Manager, search ComfyUI-Rennart and install

## How To Use

<details>
<summary>🎨 Rennart Art Color Wheel </summary>
  
## 🎨 Rennart Art Color Wheel

An interactive color-wheel node built around a real artistic (RYB) hue wheel — the same "red opposite green" wheel painters use, not a plain HSB circle. Instead of picking one color and computing a palette, you work directly with color markers locked onto harmony rays right on the node.

- Pick a Harmony Type: Complementary, Analogous, Triad, Split-Complementary, Double Split-Complementary, Tetradic, Monochromatic, or fully free Custom — each type locks its markers onto rays at the correct classic angles (e.g. 180° for Complementary, 120° for Triad).
- Drag Markers on the Wheel: rotate the whole ray bundle by dragging any marker around the circle, or pull a marker along its ray to shift saturation — the main color's saturation move mirrors across the whole palette, bouncing off the 0%/100% edges instead of clipping.
- Fine-Tune with H/S/B Sliders: every swatch below the wheel has its own Hue/Saturation/Brightness sliders with live numeric readouts, so you can nudge overlapping markers apart or dial in an exact shade.
- Built-in Brightness Cascade: changing the main color's brightness shifts the whole palette together, with an automatic "jump" back into a bright/dark range once a shade gets too close to black or white — keeping generated palettes visually harmonious instead of washing out.
- Flexible Output: get the palette as a HEX list/CSV string, or as a ready-to-embed "color_palette": [...] JSON fragment (ideogram_json) for dropping straight into Ideogram-style prompts.

Pro Tip: drag any secondary marker's brightness independently and the node automatically switches to Custom mode, so you can freely break the harmony rules on individual colors without losing the rest of the setup.

Интерактивная нода с цветовым кругом, построенным на настоящем художественном (RYB) круге — том самом, где напротив красного находится зелёный, а не циановый, как в обычном HSB-круге. Вместо выбора одного цвета и расчёта палитры «за кадром» вы работаете прямо с маркерами цветов, жёстко посаженными на лучи гармонии, прямо на самой ноде.

- Выбор типа гармонии: Complementary, Analogous, Triad, Split-Complementary, Double Split-Complementary, Tetradic, Monochromatic, либо полностью свободный Custom — каждый тип фиксирует маркеры на лучах под классическими углами (например, 180° для Complementary, 120° для Triad).
- Перетаскивание маркеров по кругу: двигая любой маркер по дуге, вращаете весь пучок лучей целиком; двигая вдоль луча — меняете saturation, причём движение основного цвета зеркально сдвигает saturation всей палитры, «отскакивая» от границ 0%/100%, а не обрезаясь.
- Точная настройка слайдерами H/S/B: под кругом у каждого образца свои слайдеры Hue/Saturation/Brightness с цифровым значением рядом — удобно раздвинуть слипшиеся на круге маркеры или подобрать точный оттенок.
- Встроенный "переброс" brightness: изменение яркости основного цвета сдвигает всю палитру разом, а при приближении какого-то цвета к чёрному или белому происходит автоматический "переброс" в другой диапазон — палитра остаётся художественно гармоничной, а не вымывается в один тон.
- Гибкий вывод: HEX-список/CSV-строка, либо готовый для вставки JSON-фрагмент "color_palette": [...] (ideogram_json) — можно сразу подставлять в промпты в стиле Ideogram.

Лайфхак: двигая brightness любого вторичного маркера независимо от остальных, нода сама переключается в режим Custom — можно точечно нарушить правила гармонии для одного цвета, не теряя всю остальную настройку.
<img width="897" height="1227" alt="2026-09-08_05-58-35" src="https://github.com/user-attachments/assets/66e50d83-5ab7-4f40-8487-a4b1dabc80a3" />

</details>

<details>
<summary>🎨 Rennart Palette Extractor </summary>
  
## 🎨 Rennart Palette Extractor

Extracts a dominant color palette from a reference image and returns it as a JSON fragment ready to splice into a generation prompt, plus a visual swatch strip preview.

Five extraction strategies are available from a single dropdown, so you can pick the one that fits the image — from strict dominant-color extraction to aggressive rare-accent detection:

|Method	|What it does	|Best for
|---|---|---|
|K-Means (Original)	|Plain sklearn KMeans, clusters ordered by population	|General-purpose, balanced palettes
|Weighted Frequency	|KMeans with per-pixel weights that favour rare colors	|Small bright accents on busy backgrounds
|Farthest Point Sampling	|Greedily picks the most different colors	|Maximally diverse palettes
|Two-Pass Background + Accent	|KMeans for the background, then a second pass over the worst-explained pixels	|Landscapes and cityscapes with one strong accent
|Hue Peaks (HSB)	|Peaks in a saturation-weighted hue histogram, ranked by sharpness	|Images with distinct saturated hues

All methods share the same inputs and end with the same LAB Delta-E deduplication, so switching methods is a fair comparison.

Inputs

- `image` — reference IMAGE (first frame of a batch is used)
- `num_colors` — target palette size (2–16)
- `min_delta_e` — minimum perceptual distance between kept colors
- `method` — extraction strategy (see table above)

Outputs

- `palette_json` — bare JSON fragment "color_palette": ["#RRGGBB", ...], dominant color first, ready to drop into a larger prompt JSON
- `palette_preview` — horizontal swatch strip IMAGE
- `color_count` — number of colors actually returned after deduplication

Category: Rennart/Color

---

Извлекает доминирующую цветовую палитру из референсного изображения и возвращает её в виде JSON-фрагмента, готового к вставке в промпт генерации, плюс визуальное превью из свотчей.

Пять стратегий извлечения доступны из одного выпадающего списка — от строгого выделения доминирующих цветов до агрессивного поиска редких акцентов:

|Метод	|Что делает	|Для чего лучше
|---|---|---|
|K-Means (Original)	|Обычный sklearn KMeans, кластеры отсортированы по численности	|Универсальный, сбалансированные палитры
|Weighted Frequency	|KMeans с весами пикселей, отдающими приоритет редким цветам	|Мелкие яркие акценты на пёстром фоне
|Farthest Point Sampling	|Жадно выбирает максимально разные цвета	|Максимально разнообразные палитры
|Two-Pass Background + Accent	|KMeans для фона, затем второй проход по худше всего объяснённым пикселям	|Пейзажи и городские сцены с одним сильным акцентом
|Hue Peaks (HSB)	|Пики в гистограмме hue с весом по насыщенности, ранжированные по остроте	|Изображения с выраженными насыщенными оттенками

Все методы принимают одинаковые входы и заканчиваются одной и той же дедупликацией по LAB Delta-E, поэтому переключение между методами — это честное сравнение.

Входы

- `image` — референсное IMAGE (используется первый кадр батча)
- `num_colors` — целевой размер палитры (2–16)
- `min_delta_e` — минимальное перцептивное расстояние между оставляемыми цветами
- `method` — стратегия извлечения (см. таблицу)

Выходы

- `palette_json` — голый JSON-фрагмент "color_palette": ["#RRGGBB", ...], доминирующий цвет первым, готов к вставке в большой JSON промпта
- `palette_preview` — горизонтальная полоса свотчей в виде IMAGE
- `color_count` — сколько цветов реально вернулось после дедупликации

Категория: Rennart/Color

</details>


<details>
<summary>🎨 Rennart Color Preview </summary>
  
## 🎨 Rennart Color Preview
  
Dynamic visualizer node with an adaptive grid algorithm that neatly renders array-based hex strings onto the canvas.
<br>
<img width="889" height="659" alt="2026-08-26_18-53-07" src="https://github.com/user-attachments/assets/a7add16b-b49b-4e8d-89fe-e2aa85b4f750" />
</details>

<details>
<summary>🌗 Rennart Exposure Fusion  </summary>

## 🌗 Rennart Exposure Fusion

Lifts dark shadows and recovers blown highlights from a single image — no masks, no neural networks, no visible halos.
The node builds virtual exposures from the photo (brighter for shadows, darker for highlights) and blends them
with the exposure fusion method (Mertens et al., 2007). Midtones stay untouched.
By default only luminance L (LAB) is changed, so colors stay exactly as in the source.

How it works:
- Virtual exposures are made by an honest EV shift in linear light: `+1, +2 …` up to `shadows_ev`, `−0.5 …` down to `highlights_ev`.
- Brighter copies are used only in the shadows of the source, darker copies only in its highlights — and only where the highlights have detail (flat sky or a white wall do not turn gray).
- Every copy gets a weight "how close is the tone to the middle"; weights follow image edges (guided filter), so they do not leak across light/shadow borders.
- The copies are merged with Laplacian pyramids — transitions are smooth.
- Shadows near light sources (street lamps, headlights) are not lifted, so the glow does not swell into a bright disk.

Inputs
- `image` — source image.
- `shadows_ev` — how much the shadows may be lifted, EV (0 — leave shadows). Default 1.0.
- `shadows_range` — what counts as shadows: source luminance below this value (0..1, soft edge ±0.1).
- `highlights_ev` — how much the highlights may be darkened, EV (0 — leave highlights). Default 0.5.
- `highlights_range` — what counts as highlights: source luminance above this value.
- `highlight_detail` — darken highlights only where there is detail; 0 — darken all highlights.
- `mid_tone` — target tone (0.5 — middle gray).
- `sigma` — selectivity: lower pulls harder toward `mid_tone`, higher is softer.
- `contrast_weight` — prefer copies with higher local contrast (may amplify noise in shadows).
- `saturation_weight` — prefer more saturated copies.
- `halo_control` — halo suppression: guided filter + limited pyramid depth. 0 — classic fusion.
- `protect_lights` — do not lift shadows around light sources.
- `luminance_only` — color via LAB: change only luminance L, keep a/b from the source (also 3× faster).
- `protect_tones` — shadows never get darker than the source, highlights never brighter.
- `strength` — blend of the result luminance with the source.

Outputs
- `image` — result.
- `weights_preview` — where each exposure was used: gray — source, yellow/orange — brighter copies, light blue/blue — darker copies.
- `info` — short multi-line description of the node and the settings it ran with (connect to Show Text / Show Any).

| Parameter | Typical values | Effect |
|---|---|---|
| `shadows_ev` | 0.5 – 2.0 | Higher — brighter shadows, more noise revealed |
| `highlights_ev` | 0.3 – 1.5 | Higher — more detail in highlights, risk of gray whites |
| `halo_control` | 0.3 – 0.7 | Higher — fewer halos, bright sources may slightly dim |

Only numpy is required — no extra dependencies.
The same algorithm is used in the standalone app Rennart Denoise (Exposure section).

Category: Rennart/Image

---

Высветляет провалы в тенях и возвращает детали в пересветах по одному снимку — без масок, без нейросетей, без заметных ореолов.
Нода строит из фотографии виртуальные экспозиции (светлее — для теней, темнее — для светов) и склеивает их
методом слияния экспозиций (Mertens et al., 2007). Средние тона не меняются.
По умолчанию меняется только яркость L (LAB), цвет остаётся точно как в исходнике.

Как работает:
- Виртуальные экспозиции — честный сдвиг EV в линейном свете: `+1, +2 …` до `shadows_ev`, `−0.5 …` до `highlights_ev`.
- Светлые копии участвуют только в тенях исходника, тёмные — только в его светах, и только там, где в светах есть детали (плоское небо или белая стена не сереют).
- Каждой копии даётся вес «насколько тон близок к середине»; веса следуют за краями изображения (guided filter) и не перетекают через границы «свет / тень».
- Копии склеиваются пирамидами Лапласа — переходы плавные.
- Тени рядом с источниками света (фонари, фары) не вытягиваются, чтобы свечение не раздувалось в светлый диск.

Входы
- `image` — исходное изображение.
- `shadows_ev` — насколько можно высветлить тени, EV (0 — тени не трогать). По умолчанию 1.0.
- `shadows_range` — что считать тенями: яркость исходника ниже этого значения (0..1, мягкая граница ±0.1).
- `highlights_ev` — насколько можно затемнить пересветы, EV (0 — света не трогать). По умолчанию 0.5.
- `highlights_range` — что считать светами: яркость исходника выше этого значения.
- `highlight_detail` — затемнять света только там, где есть детали; 0 — затемнять все света.
- `mid_tone` — к какому тону стремиться (0.5 — средне-серый).
- `sigma` — строгость выбора: меньше — сильнее тянет к `mid_tone`, больше — мягче.
- `contrast_weight` — предпочитать копии с бо́льшим локальным контрастом (может усилить шум в тенях).
- `saturation_weight` — предпочитать более насыщенные копии.
- `halo_control` — подавление ореолов: guided filter + ограничение глубины пирамиды. 0 — классическое слияние.
- `protect_lights` — не вытягивать тени вокруг источников света.
- `luminance_only` — цвет через LAB: менять только яркость L, цвет a/b оставить от исходника (заодно втрое быстрее).
- `protect_tones` — тени не темнее исходника, света не ярче.
- `strength` — смешивание яркости результата с исходником.

Выходы
- `image` — результат.
- `weights_preview` — где какая экспозиция использована: серый — исходник, жёлтый/оранжевый — светлые копии, голубой/синий — тёмные.
- `info` — краткое многострочное описание ноды и настроек, с которыми она отработала (подключается к Show Text / Show Any).

| Параметр | Обычные значения | Действие |
|---|---|---|
| `shadows_ev` | 0.5 – 2.0 | Больше — светлее тени, заметнее шум |
| `highlights_ev` | 0.3 – 1.5 | Больше — больше деталей в светах, риск посеревшего белого |
| `halo_control` | 0.3 – 0.7 | Больше — меньше ореолов, яркие источники могут чуть потускнеть |

Нужен только numpy — дополнительных зависимостей нет.
Тот же алгоритм работает в отдельной программе Rennart Denoise (раздел Exposure).

Категория: Rennart/Image

</details>


<details>
<summary>🧹 Rennart Denoise  </summary>

## 🧹 Rennart Denoise

The whole Rennart denoise graph in one node — no need to build a workflow of a dozen nodes.
Five restoration models are combined into two groups and blended in 8 bit exactly like the original workflow (LayerStyle Image Blend, LAB via Pillow).

How it works:
- **Delicate** — `SCUNet PSNR` and `SCUNet GAN`, each with the two-pass Rennart tiling (second pass shifted, 50/50 — removes tile seams). Optional **DeBlur**: luminance L from `1x_DeBLR`, color a/b from SCUNet. Then GAN ⟷ PSNR blend.
- **Aggressive** — `RealPLKSR` (direct pass + pass on the inverted image, 50/50) and `RealESRGAN x2` scaled back to the source size (direct + inverted). Then RealPLKSR ⟷ RealESRGAN blend.
- **Result** — Delicate ⟷ Aggressive, then `strength` (blend with the source).
- Branches with zero weight are not computed.
- Branch results are cached for the last image: changing sliders, `strength`, `deblur` re-blends in seconds instead of recomputing all models.
- Models are taken from `ComfyUI/models/upscale_models`; missing ones are downloaded automatically from [huggingface.co/Rennart](https://huggingface.co/Rennart) and checked by SHA256.

Inputs
- `image` — source image (batch supported).
- `strength` — overall strength: 0 — source, 100 — full result. Default 100.
- `delicate_aggressive` — share of Aggressive over Delicate. Default 25.
- `delicate_gan_psnr` — inside Delicate: share of SCUNet PSNR over SCUNet GAN. Default 25.
- `aggressive_plksr_esrgan` — inside Aggressive: share of RealESRGAN over RealPLKSR. Default 25.
- `esrgan_inverted_direct` — RealESRGAN: share of the direct pass over the inverted one. Default 50.
- `deblur` — DeBlur for both SCUNet branches. Default on.
- `esrgan_downscale` — filter that brings RealESRGAN x2 back to the source size: `Lanczos` (as in the graph), `Bicubic`, `Box`.
- `tile_size` — tile of the two-pass tiling; overlap = tile/4, offset = (tile − overlap)/2. Default 512.
- `precision` — `fp32` (exact) or `fp16` (faster, less VRAM, may differ slightly).

Outputs
- `image` — result.
- `delicate` — Delicate group before the final blend (black if its weight is 0).
- `aggressive` — Aggressive group before the final blend (black if its weight is 0).
- `info` — short instruction (connect to Show Text / Show Any).
- `stat` — which branches were computed, which came from the cache, time per branch and total.

Notes on models
- SCUNet works poorly on flat dark surfaces. Tip: raise `delicate_aggressive` (more Aggressive).
- 1xDeNoise_realplksr_otf can eat fine texture in places. Tip: lower `delicate_aggressive` or raise `aggressive_plksr_esrgan`.
- RealESRGAN can eat fine texture in places and often adds sharpness where it is not needed. Tip: lower `aggressive_plksr_esrgan` or `delicate_aggressive`.
- 1x_DeBLR may produce artifacts on flat surfaces. Tip: turn `deblur` off.

| Model | Author | License |
|---|---|---|
| `scunet_color_real_psnr.pth`, `scunet_color_real_gan.pth` | Kai Zhang et al. ([KAIR](https://github.com/cszn/KAIR)) | MIT |
| `1xDeNoise_realplksr_otf.safetensors` | Philip Hofmann (Phips) | CC-BY-4.0 |
| `RealESRGAN_x2plus.pth` | Xintao Wang et al. ([Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)) | BSD-3-Clause |
| `1x_DeBLR.pth` | BlackScout ([OpenModelDB](https://openmodeldb.info/models/1x-DeBLR)) | not specified |

Note: replaces the previous single-model version of this node. Old workflows with 🧹 Rennart Denoise need the node to be re-added.

Category: Rennart/Image

---

Весь шумодав Rennart в одной ноде — не нужно собирать workflow из десятка нод.
Пять моделей реставрации объединены в две группы и смешиваются в 8 бит точно как в исходном workflow (LayerStyle Image Blend, LAB через Pillow).

Как работает:
- **Delicate** — `SCUNet PSNR` и `SCUNet GAN`, каждая с двойным проходом Rennart (второй проход со сдвигом, 50/50 — убирает швы тайлов). По желанию **DeBlur**: яркость L от `1x_DeBLR`, цвет a/b от SCUNet. Затем смешивание GAN ⟷ PSNR.
- **Aggressive** — `RealPLKSR` (прямой проход + проход по инвертированной картинке, 50/50) и `RealESRGAN x2` с возвратом к исходному размеру (прямой + инвертированный). Затем смешивание RealPLKSR ⟷ RealESRGAN.
- **Итог** — Delicate ⟷ Aggressive, затем `strength` (смешивание с исходником).
- Ветки с нулевым весом не считаются.
- Результаты веток кэшируются для последнего изображения: смена ползунков, `strength`, `deblur` пересчитывается за секунды, без повторного прогона моделей.
- Модели берутся из `ComfyUI/models/upscale_models`; недостающие скачиваются автоматически с [huggingface.co/Rennart](https://huggingface.co/Rennart) и проверяются по SHA256.

Входы
- `image` — исходное изображение (пакет поддерживается).
- `strength` — общая сила: 0 — исходник, 100 — полный результат. По умолчанию 100.
- `delicate_aggressive` — доля Aggressive поверх Delicate. По умолчанию 25.
- `delicate_gan_psnr` — внутри Delicate: доля SCUNet PSNR поверх SCUNet GAN. По умолчанию 25.
- `aggressive_plksr_esrgan` — внутри Aggressive: доля RealESRGAN поверх RealPLKSR. По умолчанию 25.
- `esrgan_inverted_direct` — RealESRGAN: доля прямого прохода поверх инвертированного. По умолчанию 50.
- `deblur` — DeBlur для обеих веток SCUNet. По умолчанию включён.
- `esrgan_downscale` — фильтр возврата RealESRGAN x2 к исходному размеру: `Lanczos` (как в графе), `Bicubic`, `Box`.
- `tile_size` — тайл двойного прохода; overlap = tile/4, offset = (tile − overlap)/2. По умолчанию 512.
- `precision` — `fp32` (точно) или `fp16` (быстрее, меньше видеопамяти, результат может чуть отличаться).

Выходы
- `image` — результат.
- `delicate` — группа Delicate до итогового смешивания (чёрная, если её вес 0).
- `aggressive` — группа Aggressive до итогового смешивания (чёрная, если её вес 0).
- `info` — краткая инструкция (подключается к Show Text / Show Any).
- `stat` — какие ветки посчитаны, какие взяты из кэша, время каждой ветки и общее.

Особенности моделей
- SCUNet плохо работает на однотонных тёмных поверхностях. Подсказка: увеличьте `delicate_aggressive` (больше Aggressive).
- 1xDeNoise_realplksr_otf местами съедает мелкую текстуру. Подсказка: уменьшите `delicate_aggressive` или увеличьте `aggressive_plksr_esrgan`.
- RealESRGAN местами съедает мелкую текстуру и часто даёт резкость там, где она не нужна. Подсказка: уменьшите `aggressive_plksr_esrgan` или `delicate_aggressive`.
- 1x_DeBLR может давать артефакты на однотонных поверхностях. Подсказка: выключите `deblur`.

| Модель | Автор | Лицензия |
|---|---|---|
| `scunet_color_real_psnr.pth`, `scunet_color_real_gan.pth` | Kai Zhang и др. ([KAIR](https://github.com/cszn/KAIR)) | MIT |
| `1xDeNoise_realplksr_otf.safetensors` | Philip Hofmann (Phips) | CC-BY-4.0 |
| `RealESRGAN_x2plus.pth` | Xintao Wang и др. ([Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)) | BSD-3-Clause |
| `1x_DeBLR.pth` | BlackScout ([OpenModelDB](https://openmodeldb.info/models/1x-DeBLR)) | не указана |

Примечание: заменяет прежнюю версию ноды с одной моделью. В старых workflow 🧹 Rennart Denoise нужно поставить заново.

Категория: Rennart/Image

</details>

<details>
<summary> 🖼️ Rennart Load Image Batch </summary>

## 🖼️ Rennart Load Image Batch

Нода **Rennart Load Image Batch** загружает изображения из указанной папки по маске имени файла. Поддерживает два режима: одиночный выбор по индексу (`single_image`) и инкрементальный режим (`incremental_image`), который автоматически перебирает файлы при каждом запуске workflow (удобно для пакетной обработки или анимации). Также поддерживает опциональный вывод RGBA.

**Входы:**
- `mode` — режим загрузки: `single_image` или `incremental_image`.
- `folder_path` (STRING) — путь к папке (относительно input или абсолютный).
- `file_pattern` (STRING) — маска файла (например, `*.png` или `frame_*`), по умолчанию `*`.
- `start_index` (INT) — начальный индекс файла.
- `seed` (INT) — seed для воспроизводимости в режиме `single_image`.
- `label` (STRING) — уникальная метка для отслеживания состояния в инкрементальном режиме.
- `allow_rgba_output` (BOOLEAN) — разрешить вывод с альфа-каналом (по умолчанию выключено, конвертирует в RGB).

**Выходы:**
- `image` (IMAGE) — загруженное изображение.
- `filename` (STRING) — имя файла без расширения.
- `folder_path` (STRING) — обработанный путь к папке.
- `number_of_files` (INT) — общее количество найденных файлов.
- `current_index` (INT) — текущий индекс обработанного файла.

**Категория:** `Rennart/Image`

---

The **Rennart Load Image Batch** node loads images from a specified folder using a filename pattern. It supports two modes: single selection by index (`single_image`) and incremental mode (`incremental_image`), which automatically cycles through files on each workflow run (ideal for batch processing or animation). It also supports optional RGBA output.

**Inputs:**
- `mode` — loading mode: `single_image` or `incremental_image`.
- `folder_path` (STRING) — path to the folder (relative to input or absolute).
- `file_pattern` (STRING) — file pattern (e.g., `*.png` or `frame_*`), default `*`.
- `start_index` (INT) — starting file index.
- `seed` (INT) — seed for reproducibility in `single_image` mode.
- `label` (STRING) — unique label to track state in incremental mode.
- `allow_rgba_output` (BOOLEAN) — allow output with alpha channel (default off, converts to RGB).

**Outputs:**
- `image` (IMAGE) — the loaded image.
- `filename` (STRING) — filename without extension.
- `folder_path` (STRING) — processed folder path.
- `number_of_files` (INT) — total number of matching files found.
- `current_index` (INT) — current index of the processed file.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🧩 Rennart Image Blend </summary>

## 🧩 Rennart Image Blend

Нода **Rennart Image Blend** выполняет наложение одного изображения (слоя) на другое (фон) с поддержкой масок. Позволяет выбрать режим смешивания (как в Photoshop: multiply, screen, overlay и др.), настроить непрозрачность (opacity) и инвертировать маску. Автоматически приводит размеры батчей и изображений к общему знаменателю.

**Входы:**
- `layer_image` (IMAGE) — верхнее изображение для наложения.
- `background_image` (IMAGE) — нижнее фоновое изображение.
- `blend_mode` (STRING) — режим наложения (список доступных режимов смешивания).
- `opacity` (INT) — непрозрачность верхнего слоя (0–100), по умолчанию `100`.
- `invert_mask` (BOOLEAN) — инвертировать маску, по умолчанию `True`.
- `layer_mask` (MASK, опционально) — маска для управления областью наложения.

**Выходы:**
- `image` (IMAGE) — результат смешивания изображений.

**Категория:** `Rennart/Image`

---

The **Rennart Image Blend** node blends a layer image over a background image with mask support. It allows you to choose a blend mode (similar to Photoshop: multiply, screen, overlay, etc.), adjust opacity, and invert the mask. It automatically conforms batch sizes and image dimensions.

**Inputs:**
- `layer_image` (IMAGE) — the top image to blend.
- `background_image` (IMAGE) — the bottom background image.
- `blend_mode` (STRING) — blending mode (from the list of available modes).
- `opacity` (INT) — opacity of the top layer (0–100), default `100`.
- `invert_mask` (BOOLEAN) — invert the mask, default `True`.
- `layer_mask` (MASK, optional) — mask to control the blending area.

**Outputs:**
- `image` (IMAGE) — the blended result.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🔍 Rennart Image Comparer </summary>

## 🔍 Rennart Image Comparer

Нода **Rennart Image Comparer** предоставляет интерактивный интерфейс для визуального сравнения двух изображений прямо в окне ComfyUI. Поддерживает три режима сравнения, управляемые через фронтенд: слайдер (разделение экрана ползунком), мигание (удержание кнопки мыши для показа второго изображения) и разница (наложение с режимом смешивания "Difference").

**Входы:**
- `image_a` (IMAGE, опционально) — первое изображение для сравнения.
- `image_b` (IMAGE, опционально) — второе изображение для сравнения.

**Выходы:**
- Нода является выходной (OUTPUT_NODE) и возвращает данные только в пользовательский интерфейс для интерактивного предпросмотра.

**Категория:** `Rennart/Image`

---

The **Rennart Image Comparer** node provides an interactive UI for visually comparing two images directly within ComfyUI. It supports three comparison modes handled by the frontend: Slider (split-screen draggable line), Blink (hold mouse button to peek at image B), and Difference (overlay with difference blending).

**Inputs:**
- `image_a` (IMAGE, optional) — the first image to compare.
- `image_b` (IMAGE, optional) — the second image to compare.

**Outputs:**
- This is an output node (OUTPUT_NODE) that returns data only to the UI for interactive preview.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🎧 Rennart Load Audio </summary>

## 🎧 Rennart Load Audio

Нода **Rennart Load Audio** является улучшенной версией стандартной ноды загрузки аудио. Помимо самого аудиопотока, она возвращает длительность трека в секундах и имя файла без расширения, что упрощает динамическое именование выходных файлов или синхронизацию в сложных workflow. Поддерживает аудио- и видеофайлы.

**Входы:**
- `audio` (STRING) — выбор аудиофайла из папки input ComfyUI (с поддержкой загрузки через интерфейс).

**Выходы:**
- `audio` (AUDIO) — загруженный аудиопоток (waveform + sample_rate).
- `duration` (FLOAT) — длительность аудио в секундах.
- `filename` (STRING) — имя файла без расширения.

**Категория:** `Rennart/Audio`

---

The **Rennart Load Audio** node is an enhanced version of the standard audio loading node. In addition to the audio stream itself, it returns the track duration in seconds and the filename without extension, simplifying dynamic output naming or synchronization in complex workflows. Supports both audio and video files.

**Inputs:**
- `audio` (STRING) — audio file selection from the ComfyUI input folder (with UI upload support).

**Outputs:**
- `audio` (AUDIO) — the loaded audio stream (waveform + sample_rate).
- `duration` (FLOAT) — audio duration in seconds.
- `filename` (STRING) — filename without extension.

**Category:** `Rennart/Audio`
</details>

<details>
<summary> 🌫️ Rennart Noise Generator </summary>

## 🌫️ Rennart Noise Generator

Нода **Rennart Noise Generator** генерирует процедурный шум высокого качества. Поддерживает три типа: одиночный шум Перлина (`single`), фрактальный броуновский шум (`fbm`) и искаженный шум (`warped`). Включает тонкую настройку октав, масштаба, тайлинга (lattice или torus), а также постобработку: нормализацию, контраст, яркость и инверсию.

**Входы:**
- `width`, `height` (INT) — размеры изображения.
- `noise_type` (STRING) — тип шума: `single`, `fbm` или `warped`.
- `scale` (FLOAT) — масштаб детали в пикселях.
- `octaves` (INT) — количество октав (для fbm/warped).
- `persistence`, `lacunarity` (FLOAT) — параметры детализации шума.
- `warp_strength` (FLOAT) — сила искажения координат (только для `warped`).
- `tileable` (BOOLEAN) — сделать шум бесшовным.
- `tile_method` (STRING) — метод тайлинга: `lattice` (быстрее) или `torus` (4D-сэмплирование).
- `output_mode` (STRING) — `grayscale` или `rgb`.
- `normalize`, `invert` (BOOLEAN) — нормализация диапазона 0..1 и инверсия.
- `contrast`, `brightness` (FLOAT) — постобработка.
- `seed` (INT) — seed для воспроизводимости.
- `device` (STRING) — устройство вычислений: `auto`, `cpu` или `cuda`.

**Выходы:**
- `image` (IMAGE) — сгенерированное изображение шума.
- `image_width`, `image_height` (INT) — фактические размеры выхода.

**Категория:** `Rennart/Image`

---

The **Rennart Noise Generator** node generates high-quality procedural noise. It supports three types: single Perlin noise (`single`), fractal Brownian motion (`fbm`), and warped noise (`warped`). It includes fine-tuning for octaves, scale, tiling (lattice or torus), and post-processing: normalization, contrast, brightness, and inversion.

**Inputs:**
- `width`, `height` (INT) — image dimensions.
- `noise_type` (STRING) — noise type: `single`, `fbm`, or `warped`.
- `scale` (FLOAT) — detail scale in pixels.
- `octaves` (INT) — number of octaves (for fbm/warped).
- `persistence`, `lacunarity` (FLOAT) — noise detail parameters.
- `warp_strength` (FLOAT) — coordinate warp strength (`warped` only).
- `tileable` (BOOLEAN) — make the noise seamless.
- `tile_method` (STRING) — tiling method: `lattice` (faster) or `torus` (4D sampling).
- `output_mode` (STRING) — `grayscale` or `rgb`.
- `normalize`, `invert` (BOOLEAN) — normalize to 0..1 range and invert.
- `contrast`, `brightness` (FLOAT) — post-processing adjustments.
- `seed` (INT) — seed for reproducibility.
- `device` (STRING) — compute device: `auto`, `cpu`, or `cuda`.

**Outputs:**
- `image` (IMAGE) — the generated noise image.
- `image_width`, `image_height` (INT) — actual output dimensions.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🗺️ Rennart Normal Map Fix </summary>

## 🗺️ Rennart Normal Map Fix

Нода **Rennart Normal Map Fix** предназначена для коррекции распространенных артефактов и проблем совместимости в картах нормалей. Позволяет быстро инвертировать отдельные цветовые каналы (X, Y, Z), что критически важно при конвертации карт нормалей между стандартами OpenGL и DirectX, а также при исправлении карт, сгенерированных сторонними нейросетями.

**Входы:**
- `normal_map` (IMAGE) — исходная карта нормалей.
- `flip_red`, `flip_green`, `flip_blue` (BOOLEAN) — флаги для инверсии соответствующих цветовых каналов.

**Выходы:**
- `image` (IMAGE) — исправленная карта нормалей.

**Категория:** `Rennart/Textures`

---

The **Rennart Normal Map Fix** node is designed to correct common artifacts and compatibility issues in normal maps. It allows quick inversion of individual color channels (X, Y, Z), which is crucial when converting normal maps between OpenGL and DirectX standards, or when fixing maps generated by third-party AI models.

**Inputs:**
- `normal_map` (IMAGE) — the source normal map.
- `flip_red`, `flip_green`, `flip_blue` (BOOLEAN) — flags to invert the respective color channels.

**Outputs:**
- `image` (IMAGE) — the corrected normal map.

**Category:** `Rennart/Textures`
</details>

<details>
<summary> 🏔️ Rennart Normals to Height </summary>

## 🏔️ Rennart Normals to Height

Нода **Rennart Normals to Height** выполняет честное математическое интегрирование карты нормалей в карту высот (height map) с использованием метода Пуассона (DCT, граничные условия Неймана) или периодического FFT для бесшовных текстур. Режим `relief` создает ровный фон с локальным рельефом (без глобального наклона), а `soft` нормализация гарантирует отсутствие плоских "выжженных" участков, что идеально для карт смещения (displacement).

**Входы:**
- `normal_map` (IMAGE) — исходная карта нормалей.
- `relief` (BOOLEAN) — включить режим локального рельефа на ровном фоне.
- `tileable` (BOOLEAN) — сделать выходную карту высот бесшовной.
- `detail` (INT) — радиус фильтрации деталей в режиме relief (в пикселях).
- `smooth` (FLOAT) — сглаживание нормалей перед интегрированием (подавление шума).
- `normalize_mode` (STRING) — метод нормализации: `soft` (рекомендуется), `percentile` или `minmax`.
- `invert` (BOOLEAN) — инвертировать высоту (светлое = углубление).
- `flip_red`, `flip_green`, `flip_blue` (BOOLEAN) — коррекция каналов исходной карты.
- `work_size` (INT) — внутреннее рабочее разрешение (0 = исходный размер).

**Выходы:**
- `height` (IMAGE) — сгенерированная карта высот (grayscale).

**Категория:** `Rennart/Textures`

---

The **Rennart Normals to Height** node performs accurate mathematical integration of a normal map into a height map using Poisson integration (DCT, Neumann BC) or periodic FFT for seamless textures. The `relief` mode creates a flat background with local relief (no global tilt), and `soft` normalization ensures no flat "clipped" areas, making it ideal for displacement maps.

**Inputs:**
- `normal_map` (IMAGE) — the source normal map.
- `relief` (BOOLEAN) — enable local relief mode on a flat background.
- `tileable` (BOOLEAN) — make the output height map seamless.
- `detail` (INT) — detail filter radius in relief mode (in pixels).
- `smooth` (FLOAT) — pre-blur of normals before integration (noise suppression).
- `normalize_mode` (STRING) — normalization method: `soft` (recommended), `percentile`, or `minmax`.
- `invert` (BOOLEAN) — invert height (bright = recessed).
- `flip_red`, `flip_green`, `flip_blue` (BOOLEAN) — source map channel correction.
- `work_size` (INT) — internal working resolution (0 = native size).

**Outputs:**
- `height` (IMAGE) — the generated height map (grayscale).

**Category:** `Rennart/Textures`
</details>

<details>
<summary> 🧱 Rennart Normals to Relief </summary>

## 🧱 Rennart Normals to Relief

Нода **Rennart Normals to Relief** генерирует визуальный скульптурный барельеф из карты нормалей, имитируя освещение Ламберта на нейтральном сером фоне. В отличие от честной карты высот, эта нода предназначена для быстрого визуального превью рельефа. Поддерживает 9 пресетов направления света, настройку мягкости, амбиентного света, контраста и опциональную маску области с растушевкой.

**Входы:**
- `normal_map` (IMAGE) — исходная карта нормалей.
- `light_direction` (STRING) — пресет направления света (9 вариантов).
- `softness` (INT) — размытие нормалей перед освещением (0 = выкл., вся детализация).
- `ambient` (FLOAT) — подъём теней к свету (0.0–1.0), чтобы впадины не были черными.
- `contrast` (FLOAT) — крутизна рельефа вокруг среднего серого.
- `flip_red`, `flip_green`, `flip_blue` (BOOLEAN) — коррекция каналов исходной карты.
- `mask` (MASK, опционально) — ограничить рельеф только заданной областью.
- `mask_feather` (INT) — растушевка края маски в пикселях.

**Выходы:**
- `relief` (IMAGE) — изображение с визуальным барельефом.

**Категория:** `Rennart/Textures`

---

The **Rennart Normals to Relief** node generates a visual sculptural bas-relief from a normal map, simulating Lambertian lighting on a neutral gray background. Unlike a true height map, this node is designed for quick visual preview of the relief. It supports 9 light direction presets, softness, ambient light, contrast, and an optional area mask with feathering.

**Inputs:**
- `normal_map` (IMAGE) — the source normal map.
- `light_direction` (STRING) — light direction preset (9 options).
- `softness` (INT) — pre-blur of normals before lighting (0 = off, full detail).
- `ambient` (FLOAT) — shadow lift (0.0–1.0) to prevent pure black recesses.
- `contrast` (FLOAT) — relief steepness around mid-gray.
- `flip_red`, `flip_green`, `flip_blue` (BOOLEAN) — source map channel correction.
- `mask` (MASK, optional) — restrict relief to a specific area only.
- `mask_feather` (INT) — mask edge feathering in pixels.

**Outputs:**
- `relief` (IMAGE) — the visual bas-relief image.

**Category:** `Rennart/Textures`
</details>

<details>
<summary> 🎵 Rennart Save Audio </summary>

## 🎵 Rennart Save Audio

Нода **Rennart Save Audio** сохраняет входной аудиопоток в выходную папку ComfyUI. Поддерживает запись стандартных текстовых метаданных (например, комментариев) прямо в файл. Пустые поля метаданных игнорируются, а любое текстовое поле можно превратить в отдельный входной сокет (через контекстное меню), что удобно для динамической генерации тегов или описаний.

**Входы:**
- `audio` (AUDIO) — входной аудиопоток.
- `filename_prefix` (STRING) — префикс имени файла и путь.
- `subfolder` (STRING, опционально) — подпапка внутри директории output/temp.
- `save_output` (BOOLEAN) — сохранять в output (True) или temp (False).
- `metadata_text` (STRING, опционально) — текст для записи в метаданные файла.

**Выходы:**
- `saved_path` (STRING) — полный путь к сохраненному файлу.

**Категория:** `Rennart/Audio`

---

The **Rennart Save Audio** node saves the input audio stream to the ComfyUI output directory. It supports writing standard text metadata (e.g., comments) directly into the file. Empty metadata fields are ignored, and any text field can be converted into a separate input socket (via right-click), which is useful for dynamic tagging or descriptions.

**Inputs:**
- `audio` (AUDIO) — the input audio stream.
- `filename_prefix` (STRING) — filename prefix and path.
- `subfolder` (STRING, optional) — subfolder inside the output/temp directory.
- `save_output` (BOOLEAN) — save to output (True) or temp (False).
- `metadata_text` (STRING, optional) — text to write into the file metadata.

**Outputs:**
- `saved_path` (STRING) — full path to the saved file.

**Category:** `Rennart/Audio`
</details>

<details>
<summary> 💾 Rennart Save Image 16bit </summary>

## 💾 Rennart Save Image 16bit

Нода **Rennart Save Image 16bit** предназначена для сохранения изображений в 16-битных форматах (PNG или TIFF) без потери градиентных градаций. Это критически важно для сохранения карт высот (height), смещения (displacement) и нормалей, где 8-битное сжатие создает заметные ступенчатые артефакты (бандинг). Поддерживает выбор уровня сжатия для TIFF и сохраняет workflow в метаданных PNG.

**Входы:**
- `images` (IMAGE) — входное изображение (или батч).
- `filename_prefix` (STRING) — префикс имени файла.
- `format` (STRING) — формат файла: `png` или `tiff`.
- `tiff_compression` (STRING) — метод сжатия для TIFF (например, `none`, `deflate`).
- `bit_depth` (INT) — глубина цвета (зафиксирована на 16 для данной ноды).

**Выходы:**
- `images` (IMAGE) — исходное изображение (для проброса дальше по графу).
- `saved_paths` (STRING) — список путей к сохраненным файлам.
- `saved_dir` (STRING) — директория, в которую были сохранены файлы.

**Категория:** `Rennart/Image`

---

The **Rennart Save Image 16bit** node is designed for saving images in 16-bit formats (PNG or TIFF) without losing gradient gradations. This is critical for saving height, displacement, and normal maps, where 8-bit compression creates visible banding artifacts. It supports TIFF compression selection and embeds the workflow into PNG metadata.

**Inputs:**
- `images` (IMAGE) — input image (or batch).
- `filename_prefix` (STRING) — filename prefix.
- `format` (STRING) — file format: `png` or `tiff`.
- `tiff_compression` (STRING) — compression method for TIFF (e.g., `none`, `deflate`).
- `bit_depth` (INT) — color depth (fixed at 16 for this node).

**Outputs:**
- `images` (IMAGE) — the original image (for passthrough).
- `saved_paths` (STRING) — list of paths to the saved files.
- `saved_dir` (STRING) — the directory where the files were saved.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 📺 Rennart Save Video </summary>

## 📺 Rennart Save Video

Нода **Rennart Save Video** — это продвинутый инструмент для сохранения видео, расширяющий стандартный функционал. Поддерживает масштабирование разрешения с сохранением пропорций, гибкий выбор контейнера и кодека (включая `mov` и `prores`), микширование внешней аудиодорожки с оригинальной, а также автоматическое сохранение первого кадра в виде PNG с внедренным workflow (для восстановления графа через drag-and-drop).

**Входы:**
- `images` или `video` (IMAGE/VIDEO) — исходные кадры или видеообъект.
- `audio` (AUDIO, опционально) — внешняя аудиодорожка для микширования.
- `save_output` (BOOLEAN) — сохранять в output (True) или temp (False).
- `embed_workflow` (BOOLEAN) — внедрять метаданные workflow в видео и PNG.
- `save_image` (BOOLEAN) — сохранить первый кадр как PNG с тем же именем.
- `filename_prefix`, `subfolder` (STRING) — имя файла и подпапка.
- `fps_for_images` (FLOAT) — частота кадров (если вход — IMAGE).
- `format` (STRING) — контейнер: `auto`, `mp4`, `mkv`, `webm`, `mov`.
- `codec` (STRING) — кодек: `auto`, `h264`, `av1`, `prores` (автоматически корректирует несовместимые пары).
- `bit_depth`, `color_space` (STRING) — битность и цветовое пространство (sRGB, HDR, HDR PQ).
- `resolution` (STRING) — целевое разрешение (от 360p до 4K, с сохранением пропорций) или `original`.
- `audio_mix` (FLOAT) — баланс громкости между внешним и оригинальным аудио (0–100%).

**Выходы:**
- `video` (VIDEO) — выходной видеообъект.
- `saved_dir` (STRING) — абсолютный путь к папке сохранения.

**Категория:** `Rennart/Video`

---

The **Rennart Save Video** node is an advanced video saving tool that extends standard functionality. It supports resolution scaling with aspect ratio preservation, flexible container and codec selection (including `mov` and `prores`), mixing of external and original audio tracks, and automatically saves the first frame as a PNG with embedded workflow (for drag-and-drop graph restoration).

**Inputs:**
- `images` or `video` (IMAGE/VIDEO) — source frames or video object.
- `audio` (AUDIO, optional) — external audio track for mixing.
- `save_output` (BOOLEAN) — save to output (True) or temp (False).
- `embed_workflow` (BOOLEAN) — embed workflow metadata into video and PNG.
- `save_image` (BOOLEAN) — save the first frame as a PNG with the same name.
- `filename_prefix`, `subfolder` (STRING) — filename prefix and subfolder.
- `fps_for_images` (FLOAT) — frame rate (if input is IMAGE).
- `format` (STRING) — container: `auto`, `mp4`, `mkv`, `webm`, `mov`.
- `codec` (STRING) — codec: `auto`, `h264`, `av1`, `prores` (auto-corrects incompatible pairs).
- `bit_depth`, `color_space` (STRING) — bit depth and color space (sRGB, HDR, HDR PQ).
- `resolution` (STRING) — target resolution (360p to 4K, aspect-ratio preserved) or `original`.
- `audio_mix` (FLOAT) — volume balance between external and original audio (0–100%).

**Outputs:**
- `video` (VIDEO) — the output video object.
- `saved_dir` (STRING) — absolute path to the save directory.

**Category:** `Rennart/Video`
</details>

<details>
<summary> 🎞️ Video Crossfade (Rennart) </summary>

## 🎞️ Video Crossfade (Rennart)

Нода **Video Crossfade (Rennart)** создает плавный переход (кроссфейд) между двумя видеопоследовательностями. Позволяет точно настроить количество кадров перехода, выбрать кривую интерполяции прозрачности (линейная, ease-in, ease-out, sine и др.) и задать сдвиг (offset), чтобы пропустить первые N кадров второго видео перед началом перехода. Автоматически приводит разрешения видео к общему размеру.

**Входы:**
- `video_a` (IMAGE) — первое видео (батч кадров).
- `video_b` (IMAGE) — второе видео (батч кадров).
- `transition_frames` (INT) — количество кадров в зоне перехода.
- `mode` (STRING) — кривая интерполяции: `linear`, `ease_in`, `ease_out`, `ease_in_out`, `sine`.
- `offset` (INT) — сдвиг начала перехода в кадрах (пропуск кадров из `video_b`).

**Выходы:**
- `images` (IMAGE) — итоговый батч кадров с плавным переходом.
- `count` (INT) — общее количество кадров в выходном видео.

**Категория:** `Rennart/Video`

---

The **Video Crossfade (Rennart)** node creates a smooth transition (crossfade) between two video sequences. It allows precise control over the number of transition frames, selection of the opacity interpolation curve (linear, ease-in, ease-out, sine, etc.), and an offset to skip the first N frames of the second video before the transition begins. It automatically conforms video resolutions to a common size.

**Inputs:**
- `video_a` (IMAGE) — the first video (batch of frames).
- `video_b` (IMAGE) — the second video (batch of frames).
- `transition_frames` (INT) — number of frames in the transition zone.
- `mode` (STRING) — interpolation curve: `linear`, `ease_in`, `ease_out`, `ease_in_out`, `sine`.
- `offset` (INT) — offset of the transition start in frames (skips frames from `video_b`).

**Outputs:**
- `images` (IMAGE) — the final batch of frames with the smooth transition.
- `count` (INT) — total number of frames in the output video.

**Category:** `Rennart/Video`
</details>

<details>
<summary> 🧵 Rennart Face Stitch </summary>

## 🧵 Rennart Face Stitch

Нода **Rennart Face Stitch** вклеивает обработанный кроп лица обратно в оригинальное изображение по координатам bbox (например, из AGSoft Crop Face). Кроп автоматически ресайзится до размера bbox, так что размеры можно не согласовывать вручную. Доступны три режима вклейки: жёсткая вставка `paste`, плавный шов по краям окна `feather_blend` и сохраняющий освещение `poisson_blend` (через cv2.seamlessClone, требует opencv). Если подать овальную маску лица (например, из AGSoft Crop Face), вклейка идёт строго по ней: 1 — вклеить, 0 — оставить оригинал.

**Входы:**
- `original_image` (IMAGE) — оригинал, куда вклеивается лицо (берётся первый кадр батча).
- `cropped_image` (IMAGE) — обработанный кроп лица; при несовпадении размеров автоматически ресайзится под bbox.
- `bbox` (BBOX) — список координат `(x, y, w, h)`, например из AGSoft Crop Face.
- `bbox_index` (INT) — какой bbox из списка использовать (0 — первый), по умолчанию `0`.
- `blend_mode` — режим вклейки: `paste` (жёсткая вставка), `feather_blend` (плавный шов по краям окна, по умолчанию), `poisson_blend` (сохранение освещения; нужен opencv, при его отсутствии режим недоступен).
- `feathering` (INT) — ширина плавного шва для `feather_blend` (0–128), по умолчанию `16`.
- `face_mask` (MASK, опционально) — овал лица (1 — вклеить, 0 — оставить оригинал); автоматически ресайзится до размера bbox.

**Выходы:**
- `image` (IMAGE) — изображение с вклеенным лицом.

**Категория:** `Rennart/Image`

---

The **Rennart Face Stitch** node pastes a processed face crop back into the original image at the given bbox coordinates (e.g. from AGSoft Crop Face). The crop is automatically resized to the bbox size, so no manual size matching is needed. Three blend modes are available: hard `paste`, smooth-edged `feather_blend`, and lighting-preserving `poisson_blend` (via cv2.seamlessClone, requires opencv). If a face oval mask is provided (e.g. from AGSoft Crop Face), the stitch strictly follows it: 1 — paste, 0 — keep the original.

**Inputs:**
- `original_image` (IMAGE) — the original image to paste the face into (first batch frame is used).
- `cropped_image` (IMAGE) — the processed face crop; automatically resized to the bbox size if dimensions differ.
- `bbox` (BBOX) — list of `(x, y, w, h)` coordinates, e.g. from AGSoft Crop Face.
- `bbox_index` (INT) — which bbox from the list to use (0 — first), default `0`.
- `blend_mode` — blend mode: `paste` (hard paste), `feather_blend` (smooth edge seam, default), `poisson_blend` (lighting-preserving; requires opencv, unavailable otherwise).
- `feathering` (INT) — seam width for `feather_blend` (0–128), default `16`.
- `face_mask` (MASK, optional) — face oval mask (1 — paste, 0 — keep original); automatically resized to the bbox size.

**Outputs:**
- `image` (IMAGE) — the image with the stitched face.

**Category:** `Rennart/Image`
</details>


<details>
<summary> 🖼️ Rennart Image Pad </summary>

## 🖼️ Rennart Image Pad

Нода **Rennart Image Pad** добавляет паддинг к изображению так, чтобы его ширина и высота стали кратны заданному числу (например, 8, 16, 32, 64). Поддерживает разные режимы заполнения (`constant`, `edge`, `reflect`, `symmetric`), управляемое расположение изображения внутри нового холста (`center`, углы) и опциональную растушёвку границы. Нода корректно работает с прозрачностью: учитывает входную маску ComfyUI, альфа-канал из RGBA-изображения или считает изображение полностью непрозрачным. На выходе возвращает RGBA-изображение, маску в семантике ComfyUI (1 = прозрачное), а также новые ширину и высоту.

**Входы:**
- `image` (IMAGE) — входное изображение (батч).
- `multiple` (INT) — кратность, до которой размеры округляются вверх (1–512), по умолчанию `32`. Пример: сторона 1648 при `multiple=32` → 1664.
- `pad_mode` — режим заполнения паддинга: `constant` (сплошной цвет), `edge` (наращивание краевых пикселей), `reflect` (зеркальное отражение без повтора края), `symmetric` (зеркальное отражение с повтором края). По умолчанию `edge`.
- `resize_position` — распределение паддинга вокруг изображения: `center` (поровну), `top-left` (паддинг справа и снизу), `top-right` (слева и снизу), `bottom-left` (справа и сверху), `bottom-right` (слева и сверху). По умолчанию `center`.
- `masking` — режим прозрачности паддинга: `masked` (паддинг прозрачный, alpha=0) или `not masked` (паддинг непрозрачный, alpha=1). По умолчанию `masked`.
- `mask` (MASK, опционально) — маска в формате ComfyUI MASK (1 = прозрачное, 0 = объект), как выход LoadImage; нода инвертирует её в альфа-канал. Если не подана — берётся альфа-канал из RGBA-изображения (если есть), иначе всё изображение считается непрозрачным.
- `background_color` (опционально) — цвет фона: `white`, `black`, `gray`, `red`, `green`, `blue`, `yellow`, `cyan`, `magenta`, `orange`, `transparent`. По умолчанию `gray`. Используется только при `pad_mode = constant`.
- `feathering` (INT, опционально) — радиус растушёвки границы паддинга (0–512), по умолчанию `0` (резкая граница).

**Выходы:**
- `image` (IMAGE) — изображение с паддингом в формате RGBA.
- `mask` (MASK) — маска в семантике ComfyUI (1 = прозрачное).
- `width` (INT) — новая ширина после паддинга.
- `height` (INT) — новая высота после паддинга.

**Категория:** `Rennart/Image`

---

The **Rennart Image Pad** node pads an image so that its width and height become multiples of a given number (e.g. 8, 16, 32, 64). It supports different fill modes (`constant`, `edge`, `reflect`, `symmetric`), controllable image placement inside the new canvas (`center`, corners), and optional edge feathering. The node correctly handles transparency: it uses an input ComfyUI mask, an alpha channel from an RGBA image, or treats the image as fully opaque. It outputs an RGBA image, a mask in ComfyUI semantics (1 = transparent), and the new width and height.

**Inputs:**
- `image` (IMAGE) — input image (batch).
- `multiple` (INT) — multiple to round dimensions up to (1–512), default `32`. Example: a side of 1648 with `multiple=32` → 1664.
- `pad_mode` — padding fill mode: `constant` (solid color), `edge` (replicate edge pixels), `reflect` (mirror reflection without repeating the edge), `symmetric` (mirror reflection with repeated edge). Default `edge`.
- `resize_position` — padding distribution around the image: `center` (evenly), `top-left` (padding right and bottom), `top-right` (left and bottom), `bottom-left` (right and top), `bottom-right` (left and top). Default `center`.
- `masking` — padding transparency mode: `masked` (transparent padding, alpha=0) or `not masked` (opaque padding, alpha=1). Default `masked`.
- `mask` (MASK, optional) — mask in ComfyUI MASK format (1 = transparent, 0 = object), as output by LoadImage; the node inverts it into an alpha channel. If not provided, the alpha channel of an RGBA image is used (if present), otherwise the whole image is treated as opaque.
- `background_color` (optional) — background color: `white`, `black`, `gray`, `red`, `green`, `blue`, `yellow`, `cyan`, `magenta`, `orange`, `transparent`. Default `gray`. Used only when `pad_mode = constant`.
- `feathering` (INT, optional) — feather radius of the padding border (0–512), default `0` (sharp border).

**Outputs:**
- `image` (IMAGE) — padded image in RGBA format.
- `mask` (MASK) — mask in ComfyUI semantics (1 = transparent).
- `width` (INT) — new width after padding.
- `height` (INT) — new height after padding.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🎛️ Rennart HSV Color Correction </summary>

## 🎛️ Rennart HSV Color Correction

Advanced global color correction in a single node: Hue, Saturation, Brightness and Contrast, applied in that order with a final clamp to the valid range.

The main feature is the **saturation method** dropdown: saturation can be computed on four different bases, so you can pick how the node "perceives" brightness — from a classic HSV max-based value to Photoshop-like HSL lightness or perceptual video-standard luma (BT.601 / BT.709 / BT.2020). Different methods give visibly different results on dark and desaturated colors, which helps avoid unnatural artifacts during global grading.

**Brightness** also has four modes, so the adjustment behaves the way you expect in different contexts:

- `Exposure (Linear)` — RGB × coefficient; black stays black.
- `Gamma (Midtones)` — pulls midtones up or down without touching pure black/white; negative values brighten, positive darken.
- `Offset (Additive)` — RGB + constant; black becomes gray.
- `HSL Lightness (Classic)` — adjusts the L channel only; colors shift toward white.

**Inputs**

- `image` (IMAGE) — input image (batch supported).
- `hue` (FLOAT) — hue rotation in degrees (−180…180), default `0.0`.
- `saturation` (FLOAT) — saturation change in percent (−100…100), default `0.0`.
- `saturation_method` — how saturation is computed: `HSV (Max-Based Brightness)`, `HSL (Average Lightness)` (default), `BT.601 (SDTV)`, `BT.709 (sRGB/HDTV)`, `BT.2020 (HDR/Wide Gamut)`.
- `brightness` (FLOAT) — brightness change in percent (−100…100), default `0.0`.
- `brightness_mode` — adjustment model: `Exposure (Linear)` (default), `Gamma (Midtones)`, `Offset (Additive)`, `HSL Lightness (Classic)`.
- `contrast` (FLOAT) — contrast change in percent (−100…100), default `0.0`.

**Outputs**

- `image` (IMAGE) — corrected image.
- `info` (STRING) — short multi-line description of the node and its methods (connect to Show Text / Show Any).

Category: Rennart/Image

---

Продвинутая глобальная цветокоррекция в одной ноде: Тон (Hue), Насыщенность (Saturation), Яркость (Brightness) и Контраст (Contrast), применяемые последовательно с финальным клипом в допустимый диапазон.

Главная особенность — выпадающий список **метода насыщенности**: насыщенность можно считать на четырёх разных основах, выбирая, как нода «воспринимает» яркость — от классического HSV-значения по максимуму каналов до светимости HSL, как в Photoshop, или перцептивной яркости видео-стандартов (BT.601 / BT.709 / BT.2020). Методы заметно по-разному обрабатывают тёмные и малонасыщенные цвета — это помогает избежать неестественных артефактов при глобальной цветокоррекции.

**Яркость** тоже имеет четыре режима, чтобы настройка вела себя так, как вы ожидаете в разных задачах:

- `Exposure (Linear)` — RGB × коэффициент; чёрный остаётся чёрным.
- `Gamma (Midtones)` — «тянет» средние тона, не трогая чистый чёрный/белый; отрицательные значения осветляют, положительные затемняют.
- `Offset (Additive)` — RGB + константа; чёрный становится серым.
- `HSL Lightness (Classic)` — меняется только канал L; цвета уходят в белый.

**Входы**

- `image` (IMAGE) — входное изображение (батч поддерживается).
- `hue` (FLOAT) — поворот тона в градусах (−180…180), по умолчанию `0.0`.
- `saturation` (FLOAT) — изменение насыщенности в процентах (−100…100), по умолчанию `0.0`.
- `saturation_method` — способ расчёта насыщенности: `HSV (Max-Based Brightness)`, `HSL (Average Lightness)` (по умолчанию), `BT.601 (SDTV)`, `BT.709 (sRGB/HDTV)`, `BT.2020 (HDR/Wide Gamut)`.
- `brightness` (FLOAT) — изменение яркости в процентах (−100…100), по умолчанию `0.0`.
- `brightness_mode` — модель изменения яркости: `Exposure (Linear)` (по умолчанию), `Gamma (Midtones)`, `Offset (Additive)`, `HSL Lightness (Classic)`.
- `contrast` (FLOAT) — изменение контраста в процентах (−100…100), по умолчанию `0.0`.

**Выходы**

- `image` (IMAGE) — скорректированное изображение.
- `info` (STRING) — краткое многострочное описание ноды и её методов (подключается к Show Text / Show Any).

Категория: Rennart/Image

</details>


<details>
<summary> 📝 Rennart Image Text Captions </summary>

## 📝 Rennart Image Text Captions

Нода **Rennart Image Text Captions** ресайзит изображение (по большей оси с сохранением пропорций или точным растяжением до заданного размера) и добавляет сверху и/или снизу цветные полосы с текстом. Длинный текст автоматически переносится по строкам, выравнивается по центру, левому или правому краю. Если на вход подано RGBA-изображение, альфа-канал заменяется заливкой `background_color`. Все изображения в батче после ресайза должны получиться одинакового размера — иначе нода выдаст ошибку.

**Входы:**
- `image` (IMAGE) — входное изображение (батч).
- `target_width` (INT) — габарит по ширине (1–8192), по умолчанию `1024`. При `keep_aspect_ratio=True` не превышается.
- `target_height` (INT) — габарит по высоте (1–8192), по умолчанию `1024`. При `keep_aspect_ratio=True` не превышается.
- `keep_aspect_ratio` (BOOLEAN) — `Keep` (по умолчанию): fit по большей оси с сохранением пропорций; `Stretch`: точный ресайз до `target_width × target_height` с искажением.
- `resize_if_smaller` (BOOLEAN) — `Keep size` (по умолчанию): не увеличивать изображение, если оно меньше target; `Upscale`: увеличивать до target.
- `interpolation` — метод интерполяции: `nearest`, `bilinear`, `bicubic`, `lanczos` (по умолчанию `lanczos`).
- `text_above` (STRING) — текст над изображением. Пусто → полоса не добавляется. Длинный текст переносится по строкам.
- `text_under` (STRING) — текст под изображением. Пусто → полоса не добавляется. Длинный текст переносится по строкам.
- `text_height` (INT) — размер шрифта в пикселях (1–200), по умолчанию `12`. Высота полосы = отступ + N_строк × text_height + отступ (отступы по text_height/2).
- `text_align` — выравнивание текста: `center` (по умолчанию), `left`, `right`.
- `text_color` (INT) — цвет текста в формате RGB-int (0x000000–0xFFFFFF), по умолчанию `0x000000`.
- `background_color` (INT) — цвет фона полос и заливки RGBA (0x000000–0xFFFFFF), по умолчанию `0xFFFFFF`.

**Выходы:**
- `image` (IMAGE) — изображение с полосами текста сверху и/или снизу.

**Категория:** `Rennart/Image`

---

The **Rennart Image Text Captions** node resizes an image (fit by the longer axis with preserved aspect ratio, or exact stretch to a target size) and adds colored strips with text above and/or below it. Long text is automatically word-wrapped and aligned to the center, left, or right. If an RGBA image is provided, its alpha channel is replaced by the `background_color` fill. All images in the batch must end up with the same size after resizing — otherwise the node raises an error.

**Inputs:**
- `image` (IMAGE) — input image (batch).
- `target_width` (INT) — width bound (1–8192), default `1024`. Not exceeded when `keep_aspect_ratio=True`.
- `target_height` (INT) — height bound (1–8192), default `1024`. Not exceeded when `keep_aspect_ratio=True`.
- `keep_aspect_ratio` (BOOLEAN) — `Keep` (default): fit by the longer axis with preserved aspect ratio; `Stretch`: exact resize to `target_width × target_height` with distortion.
- `resize_if_smaller` (BOOLEAN) — `Keep size` (default): do not upscale if the image is smaller than target; `Upscale`: upscale to target.
- `interpolation` — interpolation method: `nearest`, `bilinear`, `bicubic`, `lanczos` (default `lanczos`).
- `text_above` (STRING) — text above the image. Empty → no strip is added. Long text is word-wrapped.
- `text_under` (STRING) — text below the image. Empty → no strip is added. Long text is word-wrapped.
- `text_height` (INT) — font size in pixels (1–200), default `12`. Strip height = padding + N_lines × text_height + padding (paddings are text_height/2).
- `text_align` — text alignment: `center` (default), `left`, `right`.
- `text_color` (INT) — text color as an RGB-int (0x000000–0xFFFFFF), default `0x000000`.
- `background_color` (INT) — background color for strips and RGBA fill (0x000000–0xFFFFFF), default `0xFFFFFF`.

**Outputs:**
- `image` (IMAGE) — image with text strips above and/or below.

**Category:** `Rennart/Image`
</details>


<details>
<summary> 🔄 Rennart Offset Image </summary>

## 🔄 Rennart Offset Image

Нода **Rennart Offset Image** выполняет циклический сдвиг изображения по горизонтали и вертикали. Сдвиг можно задавать двумя способами: в процентах от ширины и высоты либо в пикселях (с поддержкой отрицательных значений). Пиксели, выходящие за границу, «заворачиваются» на противоположную сторону (torch.roll). Полезно для бесшовных текстур, тайлинга и создания смещённых копий.

**Входы:**
- `pixels` (IMAGE) — входное изображение (батч).
- `offset_mode` — режим задания сдвига: `percentage` (в процентах) или `pixels` (в пикселях), по умолчанию `percentage`.
- `x_percent` (FLOAT) — горизонтальный сдвиг в процентах от ширины (0–100), по умолчанию `50.0` (используется в режиме `percentage`).
- `y_percent` (FLOAT) — вертикальный сдвиг в процентах от высоты (0–100), по умолчанию `50.0` (используется в режиме `percentage`).
- `x_pixels` (INT) — горизонтальный сдвиг в пикселях (−8192…8192), по умолчанию `0` (используется в режиме `pixels`).
- `y_pixels` (INT) — вертикальный сдвиг в пикселях (−8192…8192), по умолчанию `0` (используется в режиме `pixels`).

**Выходы:**
- `image` (IMAGE) — сдвинутое изображение.

**Категория:** `Rennart/Image`

---

The **Rennart Offset Image** node performs a cyclic shift of the image horizontally and vertically. The shift can be specified in two ways: as a percentage of width and height, or in pixels (including negative values). Pixels that go past the edge wrap around to the opposite side (torch.roll). Useful for seamless textures, tiling, and creating offset copies.

**Inputs:**
- `pixels` (IMAGE) — input image (batch).
- `offset_mode` — shift mode: `percentage` or `pixels`, default `percentage`.
- `x_percent` (FLOAT) — horizontal shift as a percentage of width (0–100), default `50.0` (used in `percentage` mode).
- `y_percent` (FLOAT) — vertical shift as a percentage of height (0–100), default `50.0` (used in `percentage` mode).
- `x_pixels` (INT) — horizontal shift in pixels (−8192…8192), default `0` (used in `pixels` mode).
- `y_pixels` (INT) — vertical shift in pixels (−8192…8192), default `0` (used in `pixels` mode).

**Outputs:**
- `image` (IMAGE) — the shifted image.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🔍 Rennart Image Upscale (Model) </summary>

## 🔍 Rennart Image Upscale (Model)

Нода **Rennart Image Upscale (Model)** объединяет загрузку модели апскейла и само увеличение изображения в одной ноде. Модель выбирается из папки `upscale_models` ComfyUI. Обработка выполняется тайлами с настраиваемым размером и перекрытием, что позволяет работать с большими изображениями на ограниченной VRAM. При нехватке видеопамяти (OOM) нода может автоматически уменьшать размер тайла и продолжать работу.

**Входы:**
- `model_name` — имя модели апскейла из списка файлов в папке `upscale_models`.
- `image` (IMAGE) — входное изображение (батч).
- `tile_size` (INT) — размер тайла (плитки) в пикселях (64–4096), по умолчанию `512`. Больше — быстрее, но требует больше VRAM.
- `overlap` (INT) — перекрытие между тайлами в пикселях (0–512), по умолчанию `32`. Помогает убрать видимые швы.
- `auto_reduce_on_oom` (BOOLEAN) — автоматически уменьшать размер тайла при нехватке VRAM, по умолчанию `True`.

**Выходы:**
- `image` (IMAGE) — увеличенное изображение.

**Категория:** `Rennart/Upscale`

---

The **Rennart Image Upscale (Model)** node combines upscale model loading and image upscaling into a single node. The model is selected from the ComfyUI `upscale_models` folder. Processing is performed in tiles with configurable size and overlap, allowing large images to be handled on limited VRAM. On out-of-memory (OOM) errors, the node can automatically reduce the tile size and continue.

**Inputs:**
- `model_name` — upscale model name from the list of files in the `upscale_models` folder.
- `image` (IMAGE) — input image (batch).
- `tile_size` (INT) — tile size in pixels (64–4096), default `512`. Larger is faster but requires more VRAM.
- `overlap` (INT) — overlap between tiles in pixels (0–512), default `32`. Helps remove visible seams.
- `auto_reduce_on_oom` (BOOLEAN) — automatically reduce tile size on VRAM shortage, default `True`.

**Outputs:**
- `image` (IMAGE) — the upscaled image.

**Category:** `Rennart/Upscale`
</details>

<details>
<summary> 🎨 Generate Gradient (Rennart) </summary>

## 🎨 Generate Gradient (Rennart)

The **Generate Gradient (Rennart)** node generates a smooth gradient image from a list of color stops. Four direction modes are available: `horizontal` (left to right), `vertical` (top to bottom), `radial_corner` (from the center toward the farthest corner) and `radial_edge` (from the center toward the nearest edge — an inscribed circle). For radial modes the center can be moved anywhere in the frame. An optional `tolerance` parameter quantizes the color channels, producing a banding (posterization) effect on top of the smooth gradient.

**Inputs:**
- `width` (INT) — image width in pixels (64–4096), default `512`.
- `height` (INT) — image height in pixels (64–4096), default `512`.
- `direction` — gradient type: `horizontal`, `vertical`, `radial_corner` (center to farthest corner), `radial_edge` (center to nearest edge, inscribed circle).
- `tolerance` (INT) — channel quantization (banding), works in all modes (0–255), default `0` — no quantization.
- `gradient_stops` (STRING, multiline) — color stops, one per line in the format `position:R,G,B` (position 0–100), e.g. `0:255,0,0`. Areas before the first and after the last stop are filled with the edge colors.
- `radial_center_x` (FLOAT) — X of the radial gradient center (fraction of width, 0.0–1.0), default `0.5`. Used only in `radial_*` modes.
- `radial_center_y` (FLOAT) — Y of the radial gradient center (fraction of height, 0.0–1.0), default `0.5`. Used only in `radial_*` modes.

**Outputs:**
- `image` (IMAGE) — the generated gradient image.

**Category:** `Rennart/Image`

---

Нода **Generate Gradient (Rennart)** генерирует плавный градиент по списку цветовых остановок. Доступны четыре режима направления: `horizontal` (слева направо), `vertical` (сверху вниз), `radial_corner` (от центра к самому дальнему углу) и `radial_edge` (от центра к ближайшей границе — вписанный круг). В радиальных режимах центр можно смещать в любую точку кадра. Опциональный параметр `tolerance` огрубляет цветовые каналы, давая эффект бандинга (постеризации) поверх плавного градиента.

**Входы:**
- `width` (INT) — ширина изображения в пикселях (64–4096), по умолчанию `512`.
- `height` (INT) — высота изображения в пикселях (64–4096), по умолчанию `512`.
- `direction` — тип градиента: `horizontal`, `vertical`, `radial_corner` (от центра к дальнему углу), `radial_edge` (от центра к ближайшей границе, вписанный круг).
- `tolerance` (INT) — огрубление каналов (бандинг), работает во всех режимах (0–255), по умолчанию `0` — без огрубления.
- `gradient_stops` (STRING, многострочный) — цветовые остановки, по одной на строку в формате `позиция:R,G,B` (позиция 0–100), например `0:255,0,0`. Области до первой и после последней остановки заливаются крайними цветами.
- `radial_center_x` (FLOAT) — X центра радиального градиента (доля ширины, 0.0–1.0), по умолчанию `0.5`. Используется только в режимах `radial_*`.
- `radial_center_y` (FLOAT) — Y центра радиального градиента (доля высоты, 0.0–1.0), по умолчанию `0.5`. Используется только в режимах `radial_*`.

**Выходы:**
- `image` (IMAGE) — сгенерированное изображение градиента.

**Категория:** `Rennart/Image`
</details>

<details>
<summary> 🎨 Generate Posterize Gradient (Rennart) </summary>

## 🎨 Generate Posterize Gradient (Rennart)

The **Generate Posterize Gradient (Rennart)** node generates a stepped (posterized) gradient image from a list of color stops: between two stops the color stays flat and switches abruptly at the next stop — no interpolation. Four direction modes are available: `horizontal` (left to right), `vertical` (top to bottom), `radial_corner` (from the center toward the farthest corner) and `radial_edge` (from the center toward the nearest edge — an inscribed circle). For radial modes the center can be moved anywhere in the frame.

**Inputs:**
- `width` (INT) — image width in pixels (64–4096), default `512`.
- `height` (INT) — image height in pixels (64–4096), default `512`.
- `direction` — gradient type: `horizontal`, `vertical`, `radial_corner` (center to farthest corner), `radial_edge` (center to nearest edge, inscribed circle).
- `gradient_stops` (STRING, multiline) — color stops, one per line in the format `position:R,G,B` (position 0–100), e.g. `0:0,0,0`. Each interval keeps the color of its starting stop; the area past the last stop is filled with the last color.
- `radial_center_x` (FLOAT) — X of the radial gradient center (fraction of width, 0.0–1.0), default `0.5`. Used only in `radial_*` modes.
- `radial_center_y` (FLOAT) — Y of the radial gradient center (fraction of height, 0.0–1.0), default `0.5`. Used only in `radial_*` modes.

**Outputs:**
- `image` (IMAGE) — the generated stepped gradient image.

**Category:** `Rennart/Image`

---

Нода **Generate Posterize Gradient (Rennart)** генерирует ступенчатый (постеризованный) градиент по списку цветовых остановок: между двумя остановками цвет остаётся постоянным и резко переключается на следующей — без интерполяции. Доступны четыре режима направления: `horizontal` (слева направо), `vertical` (сверху вниз), `radial_corner` (от центра к самому дальнему углу) и `radial_edge` (от центра к ближайшей границе — вписанный круг). В радиальных режимах центр можно смещать в любую точку кадра.

**Входы:**
- `width` (INT) — ширина изображения в пикселях (64–4096), по умолчанию `512`.
- `height` (INT) — высота изображения в пикселях (64–4096), по умолчанию `512`.
- `direction` — тип градиента: `horizontal`, `vertical`, `radial_corner` (от центра к дальнему углу), `radial_edge` (от центра к ближайшей границе, вписанный круг).
- `gradient_stops` (STRING, многострочный) — цветовые остановки, по одной на строку в формате `позиция:R,G,B` (позиция 0–100), например `0:0,0,0`. Каждый интервал держит цвет своей начальной остановки; область за последней остановкой заливается последним цветом.
- `radial_center_x` (FLOAT) — X центра радиального градиента (доля ширины, 0.0–1.0), по умолчанию `0.5`. Используется только в режимах `radial_*`.
- `radial_center_y` (FLOAT) — Y центра радиального градиента (доля высоты, 0.0–1.0), по умолчанию `0.5`. Используется только в режимах `radial_*`.

**Выходы:**
- `image` (IMAGE) — сгенерированное изображение ступенчатого градиента.

**Категория:** `Rennart/Image`
</details>

<details>
<summary> 🧩 Rennart Blend Images Multi </summary>

## 🧩 Rennart Blend Images Multi

The **Rennart Blend Images Multi** node sequentially blends up to 6 images with a chosen blend mode, in the order `image_1 ⊕ image_2 ⊕ image_3 ⊕ ...`. Four modes are available: `multiply` (a × b), `screen` (1 − (1−a)(1−b)), `darken` (min) and `lighten` (max). All images are automatically conformed to the first input: resized to its dimensions (lanczos), batches are matched (a single frame expands, otherwise trimmed to the smallest batch), and extra channels are dropped to the common minimum. If only one image is connected, it passes through unchanged; if none — the node raises an error.

**Inputs:**
- `blend_mode` — blend mode applied sequentially to all connected images: `multiply` (default), `screen`, `darken`, `lighten`.
- `image_1` … `image_6` (IMAGE, optional) — images to blend. All sizes are conformed to `image_1`; at least one must be connected, blending requires two or more.

**Outputs:**
- `image` (IMAGE) — the blended image (clamped to 0–1).

**Category:** `Rennart/Image`

---

Нода **Rennart Blend Images Multi** последовательно смешивает до 6 изображений выбранным режимом наложения в порядке `image_1 ⊕ image_2 ⊕ image_3 ⊕ ...`. Доступны четыре режима: `multiply` (a × b), `screen` (1 − (1−a)(1−b)), `darken` (min) и `lighten` (max). Все изображения автоматически приводятся к первому входу: ресайзятся под его размер (lanczos), батчи выравниваются (одиночный кадр расширяется, иначе всё обрезается до минимального батча), а лишние каналы отбрасываются до общего минимума. Если подключено одно изображение — оно проходит насквозь без изменений; если ни одного — нода выдаёт ошибку.

**Входы:**
- `blend_mode` — режим наложения, применяется последовательно ко всем подключённым изображениям: `multiply` (по умолчанию), `screen`, `darken`, `lighten`.
- `image_1` … `image_6` (IMAGE, опциональные) — изображения для смешивания. Все размеры приводятся к `image_1`; должно быть подключено минимум одно, для смешивания — два и более.

**Выходы:**
- `image` (IMAGE) — результат смешивания (клампится в 0–1).

**Категория:** `Rennart/Image`
</details>

<details>
<summary> 🎵 Rennart Audio Concatenate </summary>

## 🎵 Rennart Audio Concatenate

Нода **Rennart Audio Concatenate** последовательно склеивает несколько аудиовходов (от 2 до 30) в один аудиопоток в порядке `audio_1 → audio_2 → audio_3 → ...`. Между склейками можно добавлять паузу заданной длительности (тишину). Все входные аудио должны иметь одинаковую частоту дискретизации и одинаковое число каналов — иначе нода выдаст ошибку с пояснением. Пауза не добавляется после последнего аудио.

**Входы:**
- `number_of_inputs` (INT) — количество аудио для склейки (2–30), по умолчанию `2`.
- `pause_seconds` (FLOAT) — длительность паузы между склейками в секундах (0–60), по умолчанию `1.0`. `0` — без паузы.
- `audio_1` (AUDIO) — первое аудио (обязательный).
- `audio_2` (AUDIO) — второе аудио (обязательный).
- `audio_3` … `audio_30` (AUDIO, опциональные) — дополнительные аудио, используются, если `number_of_inputs` больше 2.

**Выходы:**
- `audio` (AUDIO) — склеенный аудиопоток.

**Категория:** `Rennart/Audio`

---

The **Rennart Audio Concatenate** node concatenates multiple audio inputs (from 2 to 30) into a single audio stream, in the order `audio_1 → audio_2 → audio_3 → ...`. A silence pause of a chosen duration can be inserted between the joined clips. All input audios must share the same sample rate and the same number of channels — otherwise the node raises a descriptive error. No pause is added after the last audio.

**Inputs:**
- `number_of_inputs` (INT) — number of audios to concatenate (2–30), default `2`.
- `pause_seconds` (FLOAT) — pause duration between clips in seconds (0–60), default `1.0`. `0` means no pause.
- `audio_1` (AUDIO) — first audio (required).
- `audio_2` (AUDIO) — second audio (required).
- `audio_3` … `audio_30` (AUDIO, optional) — additional audios, used when `number_of_inputs` is greater than 2.

**Outputs:**
- `audio` (AUDIO) — the concatenated audio stream.

**Category:** `Rennart/Audio`
</details>

<details>
<summary> 🎨 Rennart RGBA to RGB </summary>

## 🎨 Rennart RGBA to RGB

Нода **Rennart RGBA to RGB** приводит изображение к трёхканальному виду (RGB), убирая альфа-канал и корректно обрабатывая другие варианты числа каналов. Если изображение уже RGB — возвращается без изменений; если RGBA или больше 4 каналов — берутся только первые три; если один канал (grayscale) — он дублируется в три, чтобы получить RGB. Полезно для пайплайнов, куда нужно подавать только RGB-тензоры.

**Входы:**
- `image` (IMAGE) — входное изображение (батч).

**Выходы:**
- `image` (IMAGE) — изображение с тремя каналами (RGB).

**Категория:** `Rennart/Image`

---

The **Rennart RGBA to RGB** node converts an image to a three-channel (RGB) representation by dropping the alpha channel and correctly handling other channel-count variants. If the image is already RGB, it is returned unchanged; if RGBA or more than 4 channels, only the first three are kept; if single-channel (grayscale), it is duplicated into three channels to produce RGB. Useful for pipelines that require RGB-only tensors.

**Inputs:**
- `image` (IMAGE) — input image (batch).

**Outputs:**
- `image` (IMAGE) — image with three channels (RGB).

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🎯 Rennart Pixel Drift Fix </summary>

## 🎯 Rennart Pixel Drift Fix

Нода **Rennart Pixel Drift Fix** выравнивает отредактированное изображение обратно к геометрии исходного изображения. Это полезно, когда после внешней обработки (inpainting, img2img, ручная правка и т.п.) картинка «уехала» относительно оригинала. Алгоритм находит общие ключевые точки через SIFT, сопоставляет их методом BFMatcher, фильтрует по критерию Лоу, вычисляет гомографию через RANSAC и деформирует отредактированное изображение обратно к исходной геометрии. Доступны два режима: быстрая глобальная перспективная коррекция `flat_4_points` и экспериментальная плотная нелинейная коррекция `mesh` (кусочно-аффинное преобразование).

**Входы:**
- `edited_image` (IMAGE) — изображение после редактирования (должно быть **первым** IMAGE-входом — при bypass ComfyUI пропускает именно его на выход).
- `source_image` (IMAGE) — исходное (эталонное) изображение, задающее целевую геометрию.
- `method` — метод выравнивания:
  - `flat_4_points` — быстрая глобальная перспективная коррекция (по умолчанию, даёт лучший результат).
  - `mesh` — экспериментальная плотная нелинейная коррекция на основе кусочно-аффинного преобразования.
- `max_mesh_points` (INT) — максимальное число точек для mesh-режима (100–10000), по умолчанию `400`. Большие значения повышают точность, но замедляют работу. Используется только при `method="mesh"`.

**Выходы:**
- `fixed_image` (IMAGE) — отредактированное изображение, приведённое к геометрии исходного.

**Категория:** `Rennart/Image`

---

The **Rennart Pixel Drift Fix** node aligns an edited image back to the geometry of the source image. This is useful when external processing (inpainting, img2img, manual edits, etc.) has shifted the picture relative to the original. The algorithm detects shared keypoints with SIFT, matches them with BFMatcher, filters matches using Lowe's ratio test, estimates a homography with RANSAC, and warps the edited image back to the source geometry. Two modes are available: fast global perspective correction `flat_4_points` and experimental dense non-linear correction `mesh` (piecewise affine transform).

**Inputs:**
- `edited_image` (IMAGE) — the edited image (must be the **first** IMAGE input — on bypass ComfyUI passes it straight to the output).
- `source_image` (IMAGE) — the source (reference) image that defines the target geometry.
- `method` — alignment method:
  - `flat_4_points` — fast global perspective correction (default, gives better results).
  - `mesh` — experimental dense non-linear correction based on piecewise affine transform.
- `max_mesh_points` (INT) — maximum number of points for mesh mode (100–10000), default `400`. Higher values increase accuracy but take longer. Only used when `method="mesh"`.

**Outputs:**
- `fixed_image` (IMAGE) — the edited image aligned to the source geometry.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 📅 Rennart Date String </summary>

## 📅 Rennart Date String

Нода **Rennart Date String** возвращает текущую дату и время в виде строки, отформатированной по заданному шаблону. Поддерживает стандартные директивы `strftime` (например, `%Y-%m-%d`, `%H:%M:%S`). Нода автоматически помечается как изменённая при каждом запуске workflow, что гарантирует получение актуального значения времени.

**Входы:**
- `format` (STRING) — строка формата даты/времени, по умолчанию `%Y-%m-%d`.

**Выходы:**
- `date_string` (STRING) — отформатированная строка с текущей датой и временем.

**Категория:** `Rennart/Utils`

---

The **Rennart Date String** node outputs the current date and time as a string formatted according to a user-defined template. It supports standard `strftime` directives (e.g. `%Y-%m-%d`, `%H:%M:%S`). The node is automatically marked as changed on every workflow run, ensuring an up-to-date timestamp is always returned.

**Inputs:**
- `format` (STRING) — date/time format string, default is `%Y-%m-%d`.

**Outputs:**
- `date_string` (STRING) — formatted string containing the current date and time.

**Category:** `Rennart/Utils`
</details>

<details>
<summary> 📐 Rennart Image Size </summary>

## 📐 Rennart Image Size

Нода **Rennart Image Size** возвращает размеры входного изображения (ширину и высоту), а также вычисляет длинную и короткую стороны. Дополнительно выдаёт текстовую строку с информацией о размерах. Изображение проходит через ноду без изменений.

**Входы:**
- `image` (IMAGE) — входное изображение.

**Выходы:**
- `image` (IMAGE) — исходное изображение без изменений.
- `width` (INT) — ширина изображения в пикселях.
- `height` (INT) — высота изображения в пикселях.
- `longest_side` (INT) — длина наибольшей стороны (`max(width, height)`).
- `shortest_side` (INT) — длина наименьшей стороны (`min(width, height)`).
- `info` (STRING) — строка с информацией, например `Width: 1024, Height: 768`.

**Категория:** `Rennart/Image`

---

The **Rennart Image Size** node returns the dimensions of the input image (width and height) and computes its longest and shortest sides. It also provides a text string with size information. The image itself passes through the node unchanged.

**Inputs:**
- `image` (IMAGE) — input image.

**Outputs:**
- `image` (IMAGE) — the original image, unchanged.
- `width` (INT) — image width in pixels.
- `height` (INT) — image height in pixels.
- `longest_side` (INT) — length of the longest side (`max(width, height)`).
- `shortest_side` (INT) — length of the shortest side (`min(width, height)`).
- `info` (STRING) — info string, e.g. `Width: 1024, Height: 768`.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🖼️ Rennart Load Image </summary>

## 🖼️ Rennart Load Image

Нода **Rennart Load Image** загружает изображение из входной папки ComfyUI и возвращает его тензор, маску (если есть альфа-канал или прозрачность), а также ширину, высоту и имя файла без расширения. Поддерживает многостраничные изображения (анимации), извлекая все кадры с одинаковыми размерами, и корректно обрабатывает EXIF-ориентацию.

**Входы:**
- `image` (IMAGE) — выбор изображения из списка файлов во входной директории (с возможностью загрузки через интерфейс).

**Выходы:**
- `image` (IMAGE) — загруженное изображение (или батч кадров для анимаций).
- `mask` (MASK) — маска на основе альфа-канала или прозрачности; если их нет — нулевая маска по размеру изображения.
- `width` (INT) — ширина изображения в пикселях.
- `height` (INT) — высота изображения в пикселях.
- `filename` (STRING) — имя файла без расширения.

**Категория:** `Rennart/Image`

---

The **Rennart Load Image** node loads an image from the ComfyUI input folder and returns its tensor, a mask (if an alpha channel or transparency is present), as well as its width, height, and filename without extension. It supports multi-frame images (animations) by extracting all frames of equal size, and correctly handles EXIF orientation.

**Inputs:**
- `image` (IMAGE) — image selected from the list of files in the input directory (with an upload option in the UI).

**Outputs:**
- `image` (IMAGE) — the loaded image (or a batch of frames for animations).
- `mask` (MASK) — mask derived from the alpha channel or transparency; a zero mask sized to the image if neither is present.
- `width` (INT) — image width in pixels.
- `height` (INT) — image height in pixels.
- `filename` (STRING) — filename without extension.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🔄 Rennart Offset Image </summary>

## 🔄 Rennart Offset Image

Нода **Rennart Offset Image** выполняет циклический сдвиг изображения по горизонтали и вертикали на заданный процент от ширины и высоты. Пиксели, выходящие за границу, «заворачиваются» на противоположную сторону (torch.roll). Полезно для бесшовных текстур, тайлинга и создания смещённых копий.

**Входы:**
- `pixels` (IMAGE) — входное изображение (батч).
- `x_percent` (FLOAT) — горизонтальный сдвиг в процентах от ширины (0–100), по умолчанию `50.0`.
- `y_percent` (FLOAT) — вертикальный сдвиг в процентах от высоты (0–100), по умолчанию `50.0`.

**Выходы:**
- `image` (IMAGE) — сдвинутое изображение.

**Категория:** `Rennart/Image`

---

The **Rennart Offset Image** node performs a cyclic shift of the image horizontally and vertically by a given percentage of its width and height. Pixels that go past the edge wrap around to the opposite side (torch.roll). Useful for seamless textures, tiling, and creating offset copies.

**Inputs:**
- `pixels` (IMAGE) — input image (batch).
- `x_percent` (FLOAT) — horizontal shift as a percentage of width (0–100), default `50.0`.
- `y_percent` (FLOAT) — vertical shift as a percentage of height (0–100), default `50.0`.

**Outputs:**
- `image` (IMAGE) — the shifted image.

**Category:** `Rennart/Image`
</details>

<details>
<summary> 🎲 Rennart Random Number </summary>

## 🎲 Rennart Random Number

Нода **Rennart Random Number** генерирует случайное число заданного типа (целое, дробное или булево) в указанном диапазоне с использованием seed для воспроизводимости. Поддерживает опциональное округление до кратного значения (например, 1, 5, 10, 16, 64). Возвращает результат сразу в нескольких форматах: INT, FLOAT, NUMBER, STRING и сам seed.

**Входы:**
- `number_type` — тип генерируемого числа: `integer`, `float` или `bool` (по умолчанию `integer`).
- `minimum` (FLOAT) — минимальное значение диапазона, по умолчанию `0`.
- `maximum` (FLOAT) — максимальное значение диапазона, по умолчанию `100`.
- `enable_rounding` (BOOLEAN) — включить округление числа, по умолчанию `False`.
- `round_to` (INT) — шаг округления (1, 5, 10, 16, 64 и т.д.), по умолчанию `1`.
- `seed` (INT) — seed генератора случайных чисел для воспроизводимости, по умолчанию `0`.

**Выходы:**
- `int` (INT) — результат в виде целого числа.
- `float` (FLOAT) — результат в виде дробного числа.
- `number` (NUMBER) — результат в исходном типе (INT или FLOAT).
- `string` (STRING) — строковое представление результата.
- `seed` (INT) — использованный seed.

**Категория:** `Rennart/Utils`

---

The **Rennart Random Number** node generates a random number of a chosen type (integer, float, or bool) within a specified range, using a seed for reproducibility. It optionally supports rounding to a multiple (e.g. 1, 5, 10, 16, 64). The result is returned in several formats at once: INT, FLOAT, NUMBER, STRING, along with the seed used.

**Inputs:**
- `number_type` — type of the generated number: `integer`, `float`, or `bool` (default `integer`).
- `minimum` (FLOAT) — minimum of the range, default `0`.
- `maximum` (FLOAT) — maximum of the range, default `100`.
- `enable_rounding` (BOOLEAN) — enable number rounding, default `False`.
- `round_to` (INT) — rounding step (1, 5, 10, 16, 64, etc.), default `1`.
- `seed` (INT) — random generator seed for reproducibility, default `0`.

**Outputs:**
- `int` (INT) — result as an integer.
- `float` (FLOAT) — result as a float.
- `number` (NUMBER) — result in its original type (INT or FLOAT).
- `string` (STRING) — string representation of the result.
- `seed` (INT) — the seed used.

**Category:** `Rennart/Utils`
</details>

<details>
<summary> ✂️ Rennart Image Crop </summary>

## ✂️ Rennart Image Crop

Нода **Rennart Image Crop** обрезает изображение от центра так, чтобы его ширина и высота стали кратны заданному числу (например, 8, 16, 32, 64). Это полезно для подготовки изображений к моделям, требующим размеров, кратных определённому значению (VAE, апскейлеры, пайплайны SD). Дополнительно возвращает новые размеры и длины сторон.

**Входы:**
- `image` (IMAGE) — входное изображение (батч).
- `multiple` (INT) — число, которому должны быть кратны ширина и высота после обрезки (1–512), по умолчанию `16`.

**Выходы:**
- `image` (IMAGE) — обрезанное изображение.
- `width` (INT) — новая ширина в пикселях.
- `height` (INT) — новая высота в пикселях.
- `longest_side` (INT) — длина наибольшей стороны (`max(width, height)`).
- `shortest_side` (INT) — длина наименьшей стороны (`min(width, height)`).

**Категория:** `Rennart/Image`

---

The **Rennart Image Crop** node crops the image from the center so that its width and height become multiples of a given number (e.g. 8, 16, 32, 64). This is useful for preparing images for models that require dimensions divisible by a certain value (VAE, upscalers, SD pipelines). It also returns the new dimensions and side lengths.

**Inputs:**
- `image` (IMAGE) — input image (batch).
- `multiple` (INT) — number that the width and height must be multiples of after cropping (1–512), default `16`.

**Outputs:**
- `image` (IMAGE) — the cropped image.
- `width` (INT) — new width in pixels.
- `height` (INT) — new height in pixels.
- `longest_side` (INT) — length of the longest side (`max(width, height)`).
- `shortest_side` (INT) — length of the shortest side (`min(width, height)`).

**Category:** `Rennart/Image`
</details>


## 📜 License
MIT License. Use at your own risk without any warranties. See the [LICENSE](LICENSE) file for details

## ✌️ Thanks
Some nodes and utils in this package were copied, forked, refined or remastered from:<br>
[WAS Node Suite](https://github.com/WASasquatch/was-node-suite-comfyui/)<br>
[ComfyUI_Comfyroll_CustomNodes](https://github.com/Suzie1/ComfyUI_Comfyroll_CustomNodes)<br>
[ComfyUI-Ideogram-Palette-and-Prompt-Tools](https://github.com/SurrealByDesign/ComfyUI-Ideogram-Palette-and-Prompt-Tools)<br>

Thanks to ComfyUI community for inspiration and support.<br>
Special thanks to [OreX](https://github.com/orex2121), [Raykosan](https://github.com/Raykosan), [Art-xmaster](https://github.com/Art-xmaster) for inspiration and support.<br>
If you like this node, don't forget to star on GitHub!  

## 📧 Contact
https://t.me/rinatmaksutov
