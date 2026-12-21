"""Rennart Noise Generator node for ComfyUI.

Генератор процедурного шума для масок блендинга бесшовных текстур:
  - настоящий градиентный Perlin (с fade-кривой), а не бикубический
    апскейл случайной решётки;
  - режимы наложения октав: single (одна октава), fbm (сумма октав),
    warped (domain warp — координаты искажаются вторым шумом);
  - честный tileable: периодическая решётка (lattice) или сэмплирование
    4D-шума по тору (torus);
  - пост-контролы: normalize (min-max), contrast, brightness, invert;
  - выход: grayscale (R=G=B) или RGB (три независимых шума),
    плюс числовые выходы image_width / image_height.

Файл и путь: ComfyUI/custom_nodes/ComfyUI-Rennart/Rennart_Noise_Generator.py
Категория: Rennart/Image
Зависимости: torch (есть в ComfyUI), numpy.
"""

import math

import numpy as np
import torch


# ---------------------------------------------------------------------------
# Детерминированные таблицы (одинаковый результат на CPU и GPU)
# ---------------------------------------------------------------------------

def _make_tables(seed, device, dtype):
    """Перестановочная таблица и таблица градиентов из seed."""
    rng = np.random.RandomState(seed & 0xFFFFFFFF)
    perm = np.arange(256, dtype=np.int64)
    rng.shuffle(perm)
    perm = torch.from_numpy(perm).to(device)
    g = rng.normal(size=(256, 4)).astype(np.float32)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    grad = torch.from_numpy(g).to(device=device, dtype=dtype)
    return perm, grad


def _fade(t):
    """Кривая сглаживания Перлина: 6t^5 - 15t^4 + 10t^3."""
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


# ---------------------------------------------------------------------------
# Perlin (градиентный шум). Координаты — плоские тензоры в «ячейках решётки».
# ---------------------------------------------------------------------------

def _perlin2d(x, y, perm, grad):
    """Обычный 2D Perlin, градиенты по хэшу координат."""
    xi = torch.floor(x).long()
    yi = torch.floor(y).long()
    xf = x - xi.float()
    yf = y - yi.float()
    u = _fade(xf)
    v = _fade(yf)
    acc = torch.zeros_like(xf)
    for j in range(2):
        hj = perm[(yi + j) & 255]
        for i in range(2):
            h = perm[(xi + i + hj) & 255]
            g = grad[h]
            d = g[:, 0] * (xf - i) + g[:, 1] * (yf - j)
            wgt = (u if i else (1.0 - u)) * (v if j else (1.0 - v))
            acc = acc + d * wgt
    return acc * 1.4142135623730951  # нормировка к диапазону ~[-1, 1]


def _perlin2d_periodic(x, y, px, py, perm, grad):
    """Периодический 2D Perlin: индексы узлов замкнуты по модулю (px, py) —
    шум бесшовно повторяется каждые px x py ячеек."""
    xi = torch.floor(x).long()
    yi = torch.floor(y).long()
    xf = x - xi.float()
    yf = y - yi.float()
    u = _fade(xf)
    v = _fade(yf)
    acc = torch.zeros_like(xf)
    for j in range(2):
        cy = (yi + j) % py
        hj = perm[cy & 255]
        for i in range(2):
            cx = (xi + i) % px
            h = perm[(cx + hj) & 255]
            g = grad[h]
            d = g[:, 0] * (xf - i) + g[:, 1] * (yf - j)
            wgt = (u if i else (1.0 - u)) * (v if j else (1.0 - v))
            acc = acc + d * wgt
    return acc * 1.4142135623730951


def _perlin4d(x, y, z, w, perm, grad):
    """4D Perlin — используется для бесшовного тайлинга по тору:
    плоскость тайла заворачивается на две окружности в 4D."""
    xi = torch.floor(x).long()
    yi = torch.floor(y).long()
    zi = torch.floor(z).long()
    wi = torch.floor(w).long()
    xf = x - xi.float()
    yf = y - yi.float()
    zf = z - zi.float()
    wf = w - wi.float()
    u = _fade(xf)
    v = _fade(yf)
    s = _fade(zf)
    t = _fade(wf)
    acc = torch.zeros_like(xf)
    for l in range(2):
        hw = perm[(wi + l) & 255]
        tw = t if l else (1.0 - t)
        for k in range(2):
            hz = perm[(zi + k + hw) & 255]
            tz = (s if k else (1.0 - s)) * tw
            for j in range(2):
                hy = perm[(yi + j + hz) & 255]
                tzy = (v if j else (1.0 - v)) * tz
                for i in range(2):
                    h = perm[(xi + i + hy) & 255]
                    g = grad[h]
                    d = (g[:, 0] * (xf - i) + g[:, 1] * (yf - j)
                         + g[:, 2] * (zf - k) + g[:, 3] * (wf - l))
                    acc = acc + d * (u if i else (1.0 - u)) * tzy
    return acc * 1.6  # эмпирическая нормировка к ~[-1, 1]


# ---------------------------------------------------------------------------
# Движок: координаты, октавы, режимы наложения
# ---------------------------------------------------------------------------

_TWO_PI = 2.0 * math.pi


def _sample_octave(method, xs, ys, width, height, scale, freq,
                   off_x, off_y, px, py, perm, grad, dtype, device):
    """Одна октава Perlin-шума, значения ~[-1, 1]. Плоские тензоры (N,)."""
    x = xs + off_x
    y = ys + off_y
    if method == "lattice":
        # координаты в ячейках: целое число периодов на тайл
        fx = max(1, int(round(px * freq)))
        fy = max(1, int(round(py * freq)))
        cx = x / width * fx
        cy = y / height * fy
        return _perlin2d_periodic(cx, cy, fx, fy, perm, grad)
    if method == "torus":
        # плоскость тайла -> две окружности в 4D
        a = width / (_TWO_PI * scale) * freq
        b = height / (_TWO_PI * scale) * freq
        theta = _TWO_PI * x / width
        phi = _TWO_PI * y / height
        cx = a * torch.cos(theta)
        cy = a * torch.sin(theta)
        cz = b * torch.cos(phi)
        cw = b * torch.sin(phi)
        return _perlin4d(cx, cy, cz, cw, perm, grad)
    # method == "none" — без бесшовности
    cx = x / scale * freq
    cy = y / scale * freq
    return _perlin2d(cx, cy, perm, grad)


def _fractal(width, height, scale, octaves, persistence, lacunarity,
             method, perm, grad, dtype, device,
             off_x=None, off_y=None):
    """Сумма октав с амплитудами persistence^k и частотами lacunarity^k.
    Результат ~[-1, 1]."""
    ys, xs = torch.meshgrid(
        torch.arange(height, device=device, dtype=dtype),
        torch.arange(width, device=device, dtype=dtype),
        indexing="ij")
    xs = xs.reshape(-1)
    ys = ys.reshape(-1)
    if off_x is None:
        off_x = torch.zeros_like(xs)
        off_y = torch.zeros_like(ys)

    px = max(1, int(round(width / scale)))
    py = max(1, int(round(height / scale)))

    total = torch.zeros_like(xs)
    amp = 1.0
    max_amp = 0.0
    freq = 1.0
    for _ in range(octaves):
        n = _sample_octave(method, xs, ys, width, height, scale, freq,
                           off_x, off_y, px, py, perm, grad, dtype, device)
        total = total + n * amp
        max_amp += amp
        amp *= persistence
        freq *= lacunarity
    return total / max(max_amp, 1e-7)


def _generate_channel(noise_type, width, height, scale, octaves,
                      persistence, lacunarity, warp_strength,
                      method, seed, device, dtype):
    perm, grad = _make_tables(seed, device, dtype)
    octs = 1 if noise_type == "single" else octaves

    off_x = off_y = None
    if noise_type == "warped" and warp_strength > 0:
        # поля искажения должны быть бесшовными тем же методом
        perm_w, grad_w = _make_tables(seed + 7919, device, dtype)
        wx = _fractal(width, height, scale, octs,
                      persistence, lacunarity, method, perm_w, grad_w, dtype, device)
        perm_w2, grad_w2 = _make_tables(seed + 104729, device, dtype)
        wy = _fractal(width, height, scale, octs,
                      persistence, lacunarity, method, perm_w2, grad_w2, dtype, device)
        off_x = warp_strength * scale * wx
        off_y = warp_strength * scale * wy

    out = _fractal(width, height, scale, octs,
                   persistence, lacunarity, method, perm, grad, dtype, device,
                   off_x, off_y)
    out = out * 0.5 + 0.5

    return out.reshape(1, height, width, 1)


# ---------------------------------------------------------------------------
# Нода
# ---------------------------------------------------------------------------

class RennartNoiseGenerator:

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "width": ("INT", {"default": 512, "min": 64, "max": 8192, "step": 64}),
                "height": ("INT", {"default": 512, "min": 64, "max": 8192, "step": 64}),
                "noise_type": (["single", "fbm", "warped"],
                               {"tooltip": "single — одна октава Perlin; fbm — сумма октав; "
                                           "warped — искажение координат вторым шумом"}),
                "scale": ("FLOAT", {"default": 64.0, "min": 2.0, "max": 2048.0, "step": 1.0,
                                    "tooltip": "Размер детали в пикселях"}),
                "octaves": ("INT", {"default": 4, "min": 1, "max": 8, "step": 1}),
                "persistence": ("FLOAT", {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01}),
                "lacunarity": ("FLOAT", {"default": 2.0, "min": 1.0, "max": 4.0, "step": 0.1}),
                "warp_strength": ("FLOAT", {"default": 2.0, "min": 0.0, "max": 16.0, "step": 0.1,
                                            "tooltip": "Сила искажения в ячейках решётки "
                                                       "(только для warped)"}),
                "tileable": ("BOOLEAN", {"default": True}),
                "tile_method": (["lattice", "torus"],
                                {"tooltip": "lattice — периодическая решётка (быстрее); "
                                            "torus — 4D-сэмплирование (любые scale/lacunarity)"}),
                "output_mode": (["grayscale", "rgb"],),
                "normalize": ("BOOLEAN", {"default": True,
                                          "tooltip": "Растянуть диапазон значений на 0..1"}),
                "contrast": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 4.0, "step": 0.05}),
                "brightness": ("FLOAT", {"default": 0.0, "min": -1.0, "max": 1.0, "step": 0.01}),
                "invert": ("BOOLEAN", {"default": False}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "device": (["auto", "cpu", "cuda"],),
            }
        }

    RETURN_TYPES = ("IMAGE", "INT", "INT")
    RETURN_NAMES = ("image", "image_width", "image_height")
    FUNCTION = "generate"
    CATEGORY = "Rennart/Image"

    def generate(self, width, height, noise_type, scale, octaves,
                 persistence, lacunarity, warp_strength, tileable, tile_method,
                 output_mode, normalize, contrast, brightness, invert, seed, device):

        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        if device == "cuda" and not torch.cuda.is_available():
            print("[Rennart Noise Generator] CUDA недоступна, считаю на CPU.")
            device = "cpu"
        dev = torch.device(device)
        dtype = torch.float32

        method = tile_method if tileable else "none"

        channels = []
        for c in range(3 if output_mode == "rgb" else 1):
            channels.append(_generate_channel(
                noise_type, width, height, scale, octaves,
                persistence, lacunarity, warp_strength,
                method, seed + c * 1000, dev, dtype))
        noise = torch.cat(channels, dim=3)
        if output_mode == "grayscale":
            noise = noise.repeat(1, 1, 1, 3)

        # пост-обработка: normalize -> contrast -> brightness -> invert
        if normalize:
            lo = noise.min()
            hi = noise.max()
            noise = (noise - lo) / (hi - lo + 1e-7)
        noise = (noise - 0.5) * contrast + 0.5
        noise = noise + brightness
        if invert:
            noise = 1.0 - noise
        noise = torch.clamp(noise, 0.0, 1.0)

        return (noise.cpu(), width, height)


NODE_CLASS_MAPPINGS = {
    "RennartNoiseGenerator": RennartNoiseGenerator
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RennartNoiseGenerator": "🌫️ Rennart Noise Generator"
}
