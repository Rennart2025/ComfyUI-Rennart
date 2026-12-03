// Rennart_Image_Comparer.js
// Фронтенд для ноды RennartImageComparer.
// Режимы: Slider (линия за курсором), Blink (пока кнопка мыши зажата — видно B),
// Difference (наложение с blend-режимом "difference").
//
// Файл и путь: ComfyUI/custom_nodes/ComfyUI-Rennart/web/js/Rennart_Image_Comparer.js

import { app } from "../../../scripts/app.js";
import { api } from "../../../scripts/api.js";

const MODES = ["Slider", "Blink", "Difference"];

function imageDataToUrl(data) {
    return api.apiURL(
        `/view?filename=${encodeURIComponent(data.filename)}` +
        `&type=${data.type}&subfolder=${data.subfolder}` +
        `${app.getPreviewFormatParam()}${app.getRandParam()}`
    );
}

function getModeWidget(node) {
    return node.widgets?.find((w) => w.name === "mode");
}

function getMode(node) {
    return getModeWidget(node)?.value || "Slider";
}

// Удержание кнопки отслеживаем через rAF и app.canvas.pointer_is_down
// (проверенный паттерн rgthree), потому что надёжного node-level onMouseUp
// в litegraph нет. Кнопку отпустили где угодно — возвращаем изображение A.
function trackHold(node) {
    if (node._holdTracking) return;
    node._holdTracking = true;

    const step = () => {
        if (!app.canvas.pointer_is_down) {
            node._holdTracking = false;
            if (node.blinkIndex === 1) {
                node.blinkIndex = 0;
                node.setDirtyCanvas(true, false);
            }
            return;
        }
        requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
}

class RennartComparerWidget {
    constructor(name, node) {
        this.name = name;
        this.type = "rennart_comparer";
        this.node = node;
        this.value = { images: [] };
        this.imageAreaY = 0; // y-координата начала области картинки (node-local)
    }

    computeSize(width) {
        return [width, 4];
    }

    setImages(images) {
        this.value = { images };
        this.ensureImages();
    }

    // Лениво создаём HTMLImageElement для каждой записи (и после десериализации workflow).
    ensureImages() {
        for (const item of this.value.images) {
            if (!item.img) {
                const img = new Image();
                img.src = item.url;
                img.onload = () => this.node.setDirtyCanvas(true, true);
                item.img = img;
            }
        }
    }

    // Сравниваем первый кадр A с первым кадром B.
    getSelectedPair() {
        const images = this.value.images;
        const a = images.find((d) => d.name.startsWith("A"));
        const b = images.find((d) => d.name.startsWith("B"));
        const pair = [];
        if (a) pair.push(a);
        if (b) pair.push(b);
        return pair.length ? pair : images.slice(0, 1);
    }

    // Рамка вписывания картинки (сохранение пропорций) в область [y, nodeHeight].
    computeFrame(img, nodeWidth, areaY, areaHeight) {
        const imageAspect = img.naturalWidth / img.naturalHeight;
        const widgetAspect = nodeWidth / areaHeight;
        let targetWidth, targetHeight;
        if (imageAspect > widgetAspect) {
            targetWidth = nodeWidth;
            targetHeight = nodeWidth / imageAspect;
        } else {
            targetHeight = areaHeight;
            targetWidth = areaHeight * imageAspect;
        }
        return {
            x: (nodeWidth - targetWidth) / 2,
            y: areaY + (areaHeight - targetHeight) / 2,
            width: targetWidth,
            height: targetHeight,
        };
    }

    drawImageFit(ctx, image, areaY, frame = null, cropX = null) {
        const img = image?.img;
        if (!img?.naturalWidth || !img?.naturalHeight) return null;

        const [nodeWidth, nodeHeight] = this.node.size;
        const areaHeight = nodeHeight - areaY;
        const f = frame || this.computeFrame(img, nodeWidth, areaY, areaHeight);

        ctx.save();
        if (cropX != null) {
            const destWidth = cropX - f.x;
            if (destWidth <= 0) { ctx.restore(); return f; }
            ctx.beginPath();
            ctx.rect(f.x, f.y, Math.min(destWidth, f.width), f.height);
            ctx.clip();
        }
        ctx.drawImage(img, f.x, f.y, f.width, f.height);

        // Вертикальная линия разделения в режиме Slider.
        if (cropX != null && cropX >= f.x && cropX <= f.x + f.width) {
            ctx.beginPath();
            ctx.moveTo(cropX, f.y);
            ctx.lineTo(cropX, f.y + f.height);
            const prev = ctx.globalCompositeOperation;
            ctx.globalCompositeOperation = "difference";
            ctx.strokeStyle = "rgba(255,255,255,1)";
            ctx.stroke();
            ctx.globalCompositeOperation = prev;
        }
        ctx.restore();
        return f;
    }

    draw(ctx, node, widgetWidth, y, widgetHeight) {
        this.imageAreaY = y;
        this.ensureImages();

        const [nodeWidth, nodeHeight] = node.size;
        const areaY = y;

        const pair = this.getSelectedPair();
        if (!pair.length || !pair[0]?.img?.naturalWidth) {
            ctx.save();
            ctx.fillStyle = "rgba(180,180,180,0.5)";
            ctx.font = "13px Arial";
            ctx.textAlign = "center";
            ctx.fillText("Queue a prompt to compare images", nodeWidth / 2, areaY + 20);
            ctx.restore();
            return;
        }

        const mode = getMode(node);

        if (mode === "Blink") {
            // Пока кнопка мыши зажата — показываем B, иначе A.
            const current = pair[Math.min(node.blinkIndex || 0, pair.length - 1)];
            this.drawImageFit(ctx, current, areaY);
        } else if (mode === "Difference") {
            // Рамку берём по изображению A и в неё же рисуем B — иначе difference
            // при разных пропорциях теряет смысл.
            const frame = this.drawImageFit(ctx, pair[0], areaY);
            if (frame && pair[1]?.img?.naturalWidth) {
                ctx.save();
                ctx.globalCompositeOperation = "difference";
                ctx.drawImage(pair[1].img, frame.x, frame.y, frame.width, frame.height);
                ctx.restore();
            }
        } else {
            // Slider: A целиком, поверх — B, обрезанный по позиции курсора.
            this.drawImageFit(ctx, pair[0], areaY);
            if (node.isPointerOver && pair[1]) {
                this.drawImageFit(ctx, pair[1], areaY, null, node.pointerOverPos[0]);
            }
        }
    }

    // Сериализация без HTMLImageElement (иначе workflow не сохранится).
    serializeValue(node, index) {
        return {
            images: this.value.images.map((d) => ({
                name: d.name,
                url: d.url,
            })),
        };
    }
}

app.registerExtension({
    name: "Rennart.ImageComparer",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== "RennartImageComparer") return;

        // --- Создание ноды: виджет режима + canvas-виджет сравнения ---
        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            onNodeCreated?.apply(this, arguments);

            this.blinkIndex = 0;
            this.isPointerOver = false;
            this.pointerOverPos = [0, 0];

            this.addWidget("combo", "mode", "Slider", () => {
                // При смене режима сбрасываем зажатие, чтобы не «залипло» B.
                this.blinkIndex = 0;
                this.setDirtyCanvas(true, true);
            }, { values: MODES });

            this.comparerWidget = this.addCustomWidget(
                new RennartComparerWidget("rennart_comparer", this)
            );

            const size = this.computeSize();
            this.setSize([Math.max(512, size[0]), Math.max(460, size[1])]);
            this.setDirtyCanvas(true, true);
        };

        // --- Результат выполнения: собираем список картинок A/B ---
        const onExecuted = nodeType.prototype.onExecuted;
        nodeType.prototype.onExecuted = function (output) {
            onExecuted?.apply(this, arguments);
            if (!this.comparerWidget) return;

            const aImages = output?.a_images || [];
            const bImages = output?.b_images || [];
            const images = [];

            aImages.forEach((d) => images.push({ name: "A", url: imageDataToUrl(d) }));
            bImages.forEach((d) => images.push({ name: "B", url: imageDataToUrl(d) }));

            this.comparerWidget.setImages(images);
            this.blinkIndex = 0;
            this.setDirtyCanvas(true, true);
        };

        // --- Мышь ---
        const onMouseDown = nodeType.prototype.onMouseDown;
        nodeType.prototype.onMouseDown = function (event, pos, canvas) {
            const r = onMouseDown?.apply(this, arguments);

            // Blink: нажали на область картинки — показываем B, пока кнопка зажата.
            if (getMode(this) === "Blink" && this.comparerWidget &&
                pos[1] > this.comparerWidget.imageAreaY &&
                this.comparerWidget.getSelectedPair().length > 1) {
                this.blinkIndex = 1;
                this.setDirtyCanvas(true, false);
                trackHold(this);
            }
            return r;
        };

        const onMouseEnter = nodeType.prototype.onMouseEnter;
        nodeType.prototype.onMouseEnter = function (event) {
            onMouseEnter?.apply(this, arguments);
            this.isPointerOver = true;
            this.setDirtyCanvas(true, false);
        };

        const onMouseLeave = nodeType.prototype.onMouseLeave;
        nodeType.prototype.onMouseLeave = function (event) {
            onMouseLeave?.apply(this, arguments);
            this.isPointerOver = false;
            this.setDirtyCanvas(true, false);
        };

        const onMouseMove = nodeType.prototype.onMouseMove;
        nodeType.prototype.onMouseMove = function (event, pos, canvas) {
            onMouseMove?.apply(this, arguments);
            this.pointerOverPos = [...pos];
            if (getMode(this) === "Slider") {
                this.setDirtyCanvas(true, false);
            }
        };
    },
});
