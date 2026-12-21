"""Rennart Noise Generator node for ComfyUI.

Генератор процедурного шума для масок блендинга бесшовных текстур:
  - базовые шумы: Perlin (градиентный) и Simplex — настоящие реализации,
    а не бикубический апскейл случайной решётки;
  - режимы наложения октав: single, fbm, turbulence, ridged, billow, warped
    (domain warp — координаты искажаются вторым шумом);
  - честный tileable: периодическая решётка (lattice, только для Perlin)
    или сэмплирование 4D-шума по тору (torus, для любого базового шума);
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
# Simplex (Gustavson). 2D — обычный, 4D — для тайлинга по тору.
# ---------------------------------------------------------------------------

def _simplex2d(x, y, perm, grad):
    F2 = 0.5 * (math.sqrt(3.0) - 1.0)
    G2 = (3.0 - math.sqrt(3.0)) / 6.0
    s = (x + y) * F2
    i = torch.floor(x + s).long()
    j = torch.floor(y + s).long()
    t = (i + j).float() * G2
    x0 = x - (i.float() - t)
    y0 = y - (j.float() - t)
    i1 = (x0 > y0).long()
    j1 = 1 - i1
    x1 = x0 - i1.float() + G2
    y1 = y0 - j1.float() + G2
    x2 = x0 - 1.0 + 2.0 * G2
    y2 = y0 - 1.0 + 2.0 * G2
    ii = i & 255
    jj = j & 255
    n = torch.zeros_like(x0)

    t0 = 0.5 - x0 * x0 - y0 * y0
    m = t0 > 0
    g = grad[perm[(ii + perm[jj]) & 255]]
    t0 = torch.where(m, t0, torch.zeros_like(t0))
    n = n + t0 * t0 * t0 * t0 * (g[:, 0] * x0 + g[:, 1] * y0)

    t1 = 0.5 - x1 * x1 - y1 * y1
    m = t1 > 0
    g = grad[perm[(ii + i1 + perm[(jj + j1) & 255]) & 255]]
    t1 = torch.where(m, t1, torch.zeros_like(t1))
    n = n + t1 * t1 * t1 * t1 * (g[:, 0] * x1 + g[:, 1] * y1)

    t2 = 0.5 - x2 * x2 - y2 * y2
    m = t2 > 0
    g = grad[perm[(ii + 1 + perm[(jj + 1) & 255]) & 255]]
    t2 = torch.where(m, t2, torch.zeros_like(t2))
    n = n + t2 * t2 * t2 * t2 * (g[:, 0] * x2 + g[:, 1] * y2)

    return 70.14805770653952 * n  # нормировка к [-1, 1]


def _simplex4d(x, y, z, w, perm, grad):
    """4D Simplex (Gustavson) — для бесшовного тайлинга по тору."""
    F4 = (math.sqrt(5.0) - 1.0) / 4.0
    G4 = (5.0 - math.sqrt(5.0)) / 20.0
    s = (x + y + z + w) * F4
    i = torch.floor(x + s).long()
    j = torch.floor(y + s).long()
    k = torch.floor(z + s).long()
    l = torch.floor(w + s).long()
    t = (i + j + k + l).float() * G4
    x0 = x - (i.float() - t)
    y0 = y - (j.float() - t)
    z0 = z - (k.float() - t)
    w0 = w - (l.float() - t)

    # ранжирование координат -> порядок обхода вершин симплекса
    rx = (x0 > y0).long() + (x0 > z0).long() + (x0 > w0).long()
    ry = (y0 > x0).long() + (y0 > z0).long() + (y0 > w0).long()
    rz = (z0 > x0).long() + (z0 > y0).long() + (z0 > w0).long()
    rw = (w0 > x0).long() + (w0 > y0).long() + (w0 > z0).long()
    i1 = (rx >= 3).float(); j1 = (ry >= 3).float(); k1 = (rz >= 3).float(); l1 = (rw >= 3).float()
    i2 = (rx >= 2).float(); j2 = (ry >= 2).float(); k2 = (rz >= 2).float(); l2 = (rw >= 2).float()
    i3 = (rx >= 1).float(); j3 = (ry >= 1).float(); k3 = (rz >= 1).float(); l3 = (rw >= 1).float()

    ii = i & 255
    jj = j & 255
    kk = k & 255
    ll = l & 255

    def corner(g_mult, oi, oj, ok, ol):
        # вклад вершины симплекса: смещение (oi..ol) в ячейках + g_mult * G4
        cx = x0 - oi + g_mult * G4
        cy = y0 - oj + g_mult * G4
        cz = z0 - ok + g_mult * G4
        cw = w0 - ol + g_mult * G4
        tc = 0.6 - cx * cx - cy * cy - cz * cz - cw * cw
        m = tc > 0
        oi_l = oi.long() if torch.is_tensor(oi) else oi
        oj_l = oj.long() if torch.is_tensor(oj) else oj
        ok_l = ok.long() if torch.is_tensor(ok) else ok
        ol_l = ol.long() if torch.is_tensor(ol) else ol
        h = perm[(ii + oi_l + perm[(jj + oj_l + perm[(kk + ok_l + perm[(ll + ol_l) & 255]) & 255]) & 255]) & 255]
        g = grad[h]
        tc = torch.where(m, tc, torch.zeros_like(tc))
        return tc * tc * tc * tc * (g[:, 0] * cx + g[:, 1] * cy + g[:, 2] * cz + g[:, 3] * cw)

    n = corner(0.0, 0, 0, 0, 0)
    n = n + corner(1.0, i1, j1, k1, l1)
    n = n + corner(2.0, i2, j2, k2, l2)
    n = n + corner(3.0, i3, j3, k3, l3)
    n = n + corner(4.0, 1, 1, 1, 1)
    return 27.0 * n  # нормировка к ~[-1, 1]


# ---------------------------------------------------------------------------
# Движок: координаты, октавы, режимы наложения
# ---------------------------------------------------------------------------

_TWO_PI = 2.0 * math.pi


def _sample_octave(base, method, xs, ys, width, height, scale, freq,
                   off_x, off_y, px, py, perm, grad, dtype, device):
    """Одна октава базового шума, значения ~[-1, 1]. Плоские тензоры (N,)."""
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
        if base == "simplex":
            return _simplex4d(cx, cy, cz, cw, perm, grad)
        return _perlin4d(cx, cy, cz, cw, perm, grad)
    # method == "none" — без бесшовности
    cx = x / scale * freq
    cy = y / scale * freq
    if base == "simplex":
        return _simplex2d(cx, cy, perm, grad)
    return _perlin2d(cx, cy, perm, grad)


def _fractal(base, agg, width, height, scale, octaves, persistence, lacunarity,
             method, perm, grad, dtype, device,
             off_x=None, off_y=None):
    """Сумма октав. agg: 'signed' | 'abs' | 'ridged'. Результат:
    signed -> ~[-1, 1]; abs/ridged -> [0, 1]."""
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
        n = _sample_octave(base, method, xs, ys, width, height, scale, freq,
                           off_x, off_y, px, py, perm, grad, dtype, device)
        if agg == "abs":
            n = torch.abs(n)
        elif agg == "ridged":
            n = (1.0 - torch.abs(n)) ** 2
        total = total + n * amp
        max_amp += amp
        amp *= persistence
        freq *= lacunarity
    return total / max(max_amp, 1e-7)


def _generate_channel(noise_type, base, width, height, scale, octaves,
                      persistence, lacunarity, warp_strength,
                      method, seed, device, dtype):
    perm, grad = _make_tables(seed, device, dtype)
    octs = 1 if noise_type == "single" else octaves

    off_x = off_y = None
    if noise_type == "warped" and warp_strength > 0:
        # поля искажения должны быть бесшовными тем же методом
        perm_w, grad_w = _make_tables(seed + 7919, device, dtype)
        wx = _fractal(base, "signed", width, height, scale, octs,
                      persistence, lacunarity, method, perm_w, grad_w, dtype, device)
        perm_w2, grad_w2 = _make_tables(seed + 104729, device, dtype)
        wy = _fractal(base, "signed", width, height, scale, octs,
                      persistence, lacunarity, method, perm_w2, grad_w2, dtype, device)
        off_x = warp_strength * scale * wx
        off_y = warp_strength * scale * wy

    if noise_type in ("turbulence", "billow"):
        out = _fractal(base, "abs", width, height, scale, octs,
                       persistence, lacunarity, method, perm, grad, dtype, device,
                       off_x, off_y)
        if noise_type == "billow":
            out = out * out  # округляет «холмы», углубляет складки
    elif noise_type == "ridged":
        out = _fractal(base, "ridged", width, height, scale, octs,
                       persistence, lacunarity, method, perm, grad, dtype, device,
                       off_x, off_y)
    else:  # single / fbm / warped
        out = _fractal(base, "signed", width, height, scale, octs,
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
                "noise_type": (["single", "fbm", "turbulence", "ridged", "billow", "warped"],
                               {"tooltip": "single — одна октава; fbm — сумма октав; "
                                           "turbulence — |шум|, складки; ridged — острые хребты; "
                                           "billow — пухлые холмы; warped — искажение координат"}),
                "base_noise": (["perlin", "simplex"],),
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
                                {"tooltip": "lattice — периодическая решётка (только perlin); "
                                            "torus — 4D-сэмплирование (любой шум)"}),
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

    def generate(self, width, height, noise_type, base_noise, scale, octaves,
                 persistence, lacunarity, warp_strength, tileable, tile_method,
                 output_mode, normalize, contrast, brightness, invert, seed, device):

        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        if device == "cuda" and not torch.cuda.is_available():
            print("[Rennart Noise Generator] CUDA недоступна, считаю на CPU.")
            device = "cpu"
        dev = torch.device(device)
        dtype = torch.float32

        if not tileable:
            method = "none"
        elif tile_method == "lattice" and base_noise == "simplex":
            print("[Rennart Noise Generator] Метод lattice не поддерживается для "
                  "simplex, переключаюсь на torus.")
            method = "torus"
        else:
            method = tile_method

        channels = []
        for c in range(3 if output_mode == "rgb" else 1):
            channels.append(_generate_channel(
                noise_type, base_noise, width, height, scale, octaves,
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
