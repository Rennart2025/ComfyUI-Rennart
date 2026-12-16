"""Rennart Image Blend node for ComfyUI.

Порт LayerUtility: ImageBlend V2 (ComfyUI_LayerStyle by chflame163) с изменениями:
  - blend mode "color" приведён к логике Photoshop: сборка результата в LAB —
    канал L берётся из нижнего слоя (background), каналы a/b — из верхнего (layer);
  - порядок входов: layer_image, background_image, layer_mask;
  - файл полностью самодостаточный: все режимы наложения встроены в код ноды.
    Базовые режимы — функции пакета blend_modes (MIT License, Florian Rhiem),
    дополнительные режимы — из blendmodes.py ComfyUI_LayerStyle.

Файл и путь: ComfyUI/custom_nodes/ComfyUI-Rennart/Rennart_Image_Blend.py
Категория: Rennart/Image
"""

import numpy as np
import torch
from PIL import Image


def tensor2pil(image):
    return Image.fromarray(np.clip(255.0 * image.cpu().numpy().squeeze(), 0, 255).astype(np.uint8))


def pil2tensor(image):
    return torch.from_numpy(np.asarray(image).astype(np.float32) / 255.0).unsqueeze(0)


def _rgb_to_hsv_np(rgb):
    """Векторный RGB->HSV. rgb: float (H,W,3) в 0..1 -> hsv float (H,W,3) в 0..1."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    maxc = rgb.max(axis=-1)
    minc = rgb.min(axis=-1)
    v = maxc
    c = maxc - minc
    s = np.where(maxc > 0, c / np.maximum(maxc, 1e-12), 0.0)
    c_safe = np.where(c > 0, c, 1.0)
    rc = (maxc - r) / c_safe
    gc = (maxc - g) / c_safe
    bc = (maxc - b) / c_safe
    h = np.where(maxc == r, bc - gc, np.where(maxc == g, 2.0 + rc - bc, 4.0 + gc - rc))
    h = np.where(c > 0, (h / 6.0) % 1.0, 0.0)
    return np.dstack([h, s, v])


def _hsv_to_rgb_np(hsv):
    """Векторный HSV->RGB. hsv: float (H,W,3) в 0..1 -> rgb float (H,W,3) в 0..1."""
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    i = np.floor(h * 6.0).astype(int) % 6
    f = h * 6.0 - np.floor(h * 6.0)
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    r = np.select([i == 0, i == 1, i == 2, i == 3, i == 4, i == 5], [v, q, p, p, t, v])
    g = np.select([i == 0, i == 1, i == 2, i == 3, i == 4, i == 5], [t, v, v, q, p, p])
    b = np.select([i == 0, i == 1, i == 2, i == 3, i == 4, i == 5], [p, p, t, v, v, q])
    return np.dstack([r, g, b])


# ---------------------------------------------------------------------------
# Базовые режимы наложения — пакет blend_modes (MIT License, Florian Rhiem),
# встроены без проверок типов. Сигнатура: f(backdrop, source, opacity),
# backdrop/source — float RGBA (H,W,4) в 0..255, возвращают float RGBA 0..255.
# ---------------------------------------------------------------------------
def _compose_alpha(img_in, img_layer, opacity):
    comp_alpha = np.minimum(img_in[:, :, 3], img_layer[:, :, 3]) * opacity
    new_alpha = img_in[:, :, 3] + (1.0 - img_in[:, :, 3]) * comp_alpha
    np.seterr(divide='ignore', invalid='ignore')
    ratio = comp_alpha / new_alpha
    ratio[np.isnan(ratio)] = 0.0
    return ratio

def normal(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    if img_in_norm.shape[2] == 3:
        img_in_norm = np.dstack((img_in_norm, np.zeros(img_in_norm.shape[:2] + (3,))))
    if img_layer_norm.shape[2] == 3:
        img_layer_norm = np.dstack((img_layer_norm, np.zeros(img_layer_norm.shape[:2] + (3,))))
    img_in_alp = np.expand_dims(img_in_norm[:, :, 3], 2)
    img_layer_alp = np.expand_dims(img_layer_norm[:, :, 3], 2) * opacity
    c_out = (img_layer_norm[:, :, :3] * img_layer_alp + img_in_norm[:, :, :3] * img_in_alp * (1 - img_layer_alp)) / (img_layer_alp + img_in_alp * (1 - img_layer_alp))
    cout_alp = img_layer_alp + img_in_alp * (1 - img_layer_alp)
    c_out = np.dstack((c_out, cout_alp))
    np.nan_to_num(c_out, copy=False)
    return c_out * 255.0

def soft_light(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = (1.0 - img_in_norm[:, :, :3]) * img_in_norm[:, :, :3] * img_layer_norm[:, :, :3] + img_in_norm[:, :, :3] * (1.0 - (1.0 - img_in_norm[:, :, :3]) * (1.0 - img_layer_norm[:, :, :3]))
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def lighten_only(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = np.maximum(img_in_norm[:, :, :3], img_layer_norm[:, :, :3])
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def screen(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = 1.0 - (1.0 - img_in_norm[:, :, :3]) * (1.0 - img_layer_norm[:, :, :3])
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def dodge(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = np.minimum(img_in_norm[:, :, :3] / (1.0 - img_layer_norm[:, :, :3]), 1.0)
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def addition(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = img_in_norm[:, :, :3] + img_layer_norm[:, :, :3]
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = np.clip(comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs), 0.0, 1.0)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def darken_only(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = np.minimum(img_in_norm[:, :, :3], img_layer_norm[:, :, :3])
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def multiply(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = np.clip(img_layer_norm[:, :, :3] * img_in_norm[:, :, :3], 0.0, 1.0)
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def hard_light(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = np.greater(img_layer_norm[:, :, :3], 0.5) * np.minimum(1.0 - (1.0 - img_in_norm[:, :, :3]) * (1.0 - (img_layer_norm[:, :, :3] - 0.5) * 2.0), 1.0) + np.logical_not(np.greater(img_layer_norm[:, :, :3], 0.5)) * np.minimum(img_in_norm[:, :, :3] * (img_layer_norm[:, :, :3] * 2.0), 1.0)
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def difference(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = img_in_norm[:, :, :3] - img_layer_norm[:, :, :3]
    comp[comp < 0.0] *= -1.0
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def grain_extract(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = np.clip(img_in_norm[:, :, :3] - img_layer_norm[:, :, :3] + 0.5, 0.0, 1.0)
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def grain_merge(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = np.clip(img_in_norm[:, :, :3] + img_layer_norm[:, :, :3] - 0.5, 0.0, 1.0)
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def divide(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = np.minimum(256.0 / 255.0 * img_in_norm[:, :, :3] / (1.0 / 255.0 + img_layer_norm[:, :, :3]), 1.0)
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

def overlay(img_in, img_layer, opacity):
    img_in_norm = img_in / 255.0
    img_layer_norm = img_layer / 255.0
    ratio = _compose_alpha(img_in_norm, img_layer_norm, opacity)
    comp = np.less(img_in_norm[:, :, :3], 0.5) * (2 * img_in_norm[:, :, :3] * img_layer_norm[:, :, :3]) + np.greater_equal(img_in_norm[:, :, :3], 0.5) * (1 - 2 * (1 - img_in_norm[:, :, :3]) * (1 - img_layer_norm[:, :, :3]))
    ratio_rs = np.reshape(np.repeat(ratio, 3), [comp.shape[0], comp.shape[1], comp.shape[2]])
    img_out = comp * ratio_rs + img_in_norm[:, :, :3] * (1.0 - ratio_rs)
    img_out = np.nan_to_num(np.dstack((img_out, img_in_norm[:, :, 3])))
    return img_out * 255.0

# ---------------------------------------------------------------------------
# Дополнительные режимы — из blendmodes.py ComfyUI_LayerStyle (chflame163),
# HSV-конвертации переведены на numpy (без привязки к comfy.model_management).
# ---------------------------------------------------------------------------

def dissolve(backdrop, source, opacity):
    backdrop_norm = backdrop[:, :, :3] / 255
    source_norm = source[:, :, :3] / 255
    source_alpha_norm = source[:, :, 3] / 255
    transparency = opacity * source_alpha_norm
    random_matrix = np.random.random(source.shape[:2])
    mask = random_matrix < transparency
    blend = np.where(mask[..., None], source_norm, backdrop_norm)
    new_rgb = (1 - source_alpha_norm[..., None]) * backdrop_norm + source_alpha_norm[..., None] * blend
    new_rgb = np.clip(new_rgb, 0, 1) * 255
    new_alpha = np.maximum(backdrop[:, :, 3], source[:, :, 3])
    return np.dstack((new_rgb, new_alpha))


def _hsv_blend(backdrop, source, opacity, channel):
    backdrop_rgb = backdrop[:, :, :3] / 255.0
    source_rgb = source[:, :, :3] / 255.0
    source_alpha = source[:, :, 3] / 255.0
    backdrop_hsv = _rgb_to_hsv_np(backdrop_rgb)
    source_hsv = _rgb_to_hsv_np(source_rgb)
    new_hsv = backdrop_hsv.copy()
    w = opacity * source_alpha
    if channel == "saturation":
        new_hsv[:, :, 1] = (1 - w) * backdrop_hsv[:, :, 1] + w * source_hsv[:, :, 1]
    elif channel == "luminance":
        new_hsv[:, :, 2] = (1 - w) * backdrop_hsv[:, :, 2] + w * source_hsv[:, :, 2]
    elif channel == "hue":
        new_hsv[:, :, 0] = (1 - w) * backdrop_hsv[:, :, 0] + w * source_hsv[:, :, 0]
    new_rgb = _hsv_to_rgb_np(new_hsv)
    new_rgb = (1 - source_alpha[..., None]) * backdrop_rgb + source_alpha[..., None] * new_rgb
    new_rgb = np.clip(new_rgb, 0, 1)
    return np.dstack((new_rgb * 255, backdrop[:, :, 3])).astype(np.uint8)


def saturation(backdrop, source, opacity):
    return _hsv_blend(backdrop, source, opacity, "saturation")


def luminance(backdrop, source, opacity):
    return _hsv_blend(backdrop, source, opacity, "luminance")


def hue(backdrop, source, opacity):
    return _hsv_blend(backdrop, source, opacity, "hue")


def color(backdrop, source, opacity):
    """Blend mode "Color" по логике Photoshop: сборка в LAB —
    канал L из нижнего слоя (backdrop), каналы a/b из верхнего (source)."""
    bd_rgb = np.uint8(np.clip(backdrop[:, :, :3], 0, 255))
    src_rgb = np.uint8(np.clip(source[:, :, :3], 0, 255))
    bd_lab = np.asarray(Image.fromarray(bd_rgb, "RGB").convert("LAB"), dtype=float)
    src_lab = np.asarray(Image.fromarray(src_rgb, "RGB").convert("LAB"), dtype=float)
    source_alpha = source[:, :, 3] / 255.0

    new_lab = bd_lab.copy()
    w = (opacity * source_alpha)[..., None]
    new_lab[:, :, 1:3] = (1 - w) * bd_lab[:, :, 1:3] + w * src_lab[:, :, 1:3]

    new_rgb = np.asarray(
        Image.fromarray(np.uint8(np.clip(new_lab, 0, 255)), "LAB").convert("RGB"),
        dtype=float) / 255.0

    backdrop_rgb = backdrop[:, :, :3] / 255.0
    new_rgb = (1 - source_alpha[..., None]) * backdrop_rgb + source_alpha[..., None] * new_rgb
    new_rgb = np.clip(new_rgb, 0, 1)
    return np.dstack((new_rgb * 255, backdrop[:, :, 3])).astype(np.uint8)


def _darker_lighter_color(backdrop, source, opacity, type):
    backdrop_norm = backdrop[:, :, :3] / 255
    source_norm = source[:, :, :3] / 255
    source_alpha_norm = source[:, :, 3] / 255
    # V-канал HSV = max(r,g,b)
    backdrop_v = backdrop_norm.max(axis=-1)
    source_v = source_norm.max(axis=-1)
    if type == "dark":
        mask = source_v < backdrop_v
    else:
        mask = source_v > backdrop_v
    blend = np.where(mask[..., None], source_norm, backdrop_norm)
    new_rgb = (1 - source_alpha_norm[..., None] * opacity) * backdrop_norm + source_alpha_norm[..., None] * opacity * blend
    new_rgb = np.clip(new_rgb, 0, 1) * 255
    new_alpha = np.maximum(backdrop[:, :, 3], source[:, :, 3])
    return np.dstack((new_rgb, new_alpha))


def darker_color(backdrop, source, opacity):
    return _darker_lighter_color(backdrop, source, opacity, "dark")


def lighter_color(backdrop, source, opacity):
    return _darker_lighter_color(backdrop, source, opacity, "light")


def _simple_mode(backdrop, source, opacity, mode):
    backdrop_norm = backdrop[:, :, :3] / 255
    source_norm = source[:, :, :3] / 255
    source_alpha_norm = source[:, :, 3:4] / 255

    if mode == "linear_burn":
        blend = backdrop_norm + source_norm - 1
    elif mode == "linear_light":
        blend = backdrop_norm + (2 * source_norm) - 1
    elif mode == "color_dodge":
        blend = backdrop_norm / (1 - source_norm)
        blend = np.clip(blend, 0, 1)
    elif mode == "color_burn":
        blend = 1 - ((1 - backdrop_norm) / source_norm)
        blend = np.clip(blend, 0, 1)
    elif mode == "exclusion":
        blend = backdrop_norm + source_norm - (2 * backdrop_norm * source_norm)
    elif mode == "subtract":
        blend = backdrop_norm - source_norm
    elif mode == "vivid_light":
        blend = np.where(source_norm <= 0.5, backdrop_norm / (1 - 2 * source_norm), 1 - (1 - backdrop_norm) / (2 * source_norm - 0.5))
        blend = np.clip(blend, 0, 1)
    elif mode == "pin_light":
        blend = np.where(source_norm <= 0.5, np.minimum(backdrop_norm, 2 * source_norm), np.maximum(backdrop_norm, 2 * (source_norm - 0.5)))
    elif mode == "hard_mix":
        blend = _simple_mode(backdrop, source, opacity, "linear_light")
        blend = np.round(blend[:, :, :3] / 255)

    new_rgb = (1 - source_alpha_norm * opacity) * backdrop_norm + source_alpha_norm * opacity * blend
    new_rgb = np.clip(new_rgb, 0, 1) * 255
    new_alpha = np.maximum(backdrop[:, :, 3], source[:, :, 3])
    return np.dstack((new_rgb, new_alpha))


def linear_light(backdrop, source, opacity):
    return _simple_mode(backdrop, source, opacity, "linear_light")


def vivid_light(backdrop, source, opacity):
    return _simple_mode(backdrop, source, opacity, "vivid_light")


def pin_light(backdrop, source, opacity):
    return _simple_mode(backdrop, source, opacity, "pin_light")


def hard_mix(backdrop, source, opacity):
    return _simple_mode(backdrop, source, opacity, "hard_mix")


def linear_burn(backdrop, source, opacity):
    return _simple_mode(backdrop, source, opacity, "linear_burn")


def color_dodge(backdrop, source, opacity):
    return _simple_mode(backdrop, source, opacity, "color_dodge")


def color_burn(backdrop, source, opacity):
    return _simple_mode(backdrop, source, opacity, "color_burn")


def exclusion(backdrop, source, opacity):
    return _simple_mode(backdrop, source, opacity, "exclusion")


def subtract(backdrop, source, opacity):
    return _simple_mode(backdrop, source, opacity, "subtract")


BLEND_MODES = {
    "normal": normal,
    "dissolve": dissolve,
    "darken": darken_only,
    "multiply": multiply,
    "color burn": color_burn,
    "linear burn": linear_burn,
    "darker color": darker_color,
    "lighten": lighten_only,
    "screen": screen,
    "color dodge": color_dodge,
    "linear dodge(add)": addition,
    "lighter color": lighter_color,
    "dodge": dodge,
    "overlay": overlay,
    "soft light": soft_light,
    "hard light": hard_light,
    "vivid light": vivid_light,
    "linear light": linear_light,
    "pin light": pin_light,
    "hard mix": hard_mix,
    "difference": difference,
    "exclusion": exclusion,
    "subtract": subtract,
    "divide": divide,
    "hue": hue,
    "saturation": saturation,
    "color": color,
    "luminosity": luminance,
    "grain extract": grain_extract,
    "grain merge": grain_merge,
}


def chop_image_v2(background_image, layer_image, blend_mode, opacity):
    backdrop_prepped = np.asarray(background_image.convert('RGBA'), dtype=float)
    source_prepped = np.asarray(layer_image.convert('RGBA'), dtype=float)
    blended_np = BLEND_MODES[blend_mode](backdrop_prepped, source_prepped, opacity / 100)
    return Image.fromarray(np.uint8(np.clip(blended_np, 0, 255))).convert('RGB')


class RennartImageBlend:

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "layer_image": ("IMAGE",),        # верхний слой
                "background_image": ("IMAGE",),   # нижний слой
                "blend_mode": (list(BLEND_MODES.keys()),),  # режим наложения
                "opacity": ("INT", {"default": 100, "min": 0, "max": 100, "step": 1}),
                "invert_mask": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "layer_mask": ("MASK",),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "image_blend"
    CATEGORY = "Rennart/Image"

    def image_blend(self, layer_image, background_image,
                    blend_mode, opacity, invert_mask,
                    layer_mask=None):

        b_images = []
        l_images = []
        l_masks = []
        ret_images = []
        for b in background_image:
            b_images.append(torch.unsqueeze(b, 0))
        for l in layer_image:
            l_images.append(torch.unsqueeze(l, 0))
            m = tensor2pil(l)
            if m.mode == 'RGBA':
                l_masks.append(m.split()[-1])
            else:
                l_masks.append(Image.new('L', m.size, 'white'))
        if layer_mask is not None:
            if layer_mask.dim() == 2:
                layer_mask = torch.unsqueeze(layer_mask, 0)
            l_masks = []
            for m in layer_mask:
                if invert_mask:
                    m = 1 - m
                l_masks.append(tensor2pil(torch.unsqueeze(m, 0)).convert('L'))
        max_batch = max(len(b_images), len(l_images), len(l_masks))
        for i in range(max_batch):
            background = b_images[i] if i < len(b_images) else b_images[-1]
            layer = l_images[i] if i < len(l_images) else l_images[-1]
            _mask = l_masks[i] if i < len(l_masks) else l_masks[-1]

            _canvas = tensor2pil(background).convert('RGB')
            _layer = tensor2pil(layer).convert('RGB')

            if _mask.size != _layer.size:
                _mask = Image.new('L', _layer.size, 'white')
                print("[Rennart Image Blend] Warning: mask size mismatch, mask dropped!")

            # Синтез слоя
            _comp = chop_image_v2(_canvas, _layer, blend_mode, opacity)
            _canvas.paste(_comp, mask=_mask)

            ret_images.append(pil2tensor(_canvas))
        print(f"[Rennart Image Blend] Processed {len(ret_images)} image(s).")
        return (torch.cat(ret_images, dim=0),)


NODE_CLASS_MAPPINGS = {
    "RennartImageBlend": RennartImageBlend
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "RennartImageBlend": "🧩 Rennart Image Blend"
}
