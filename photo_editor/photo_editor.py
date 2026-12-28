"""日経ソフトウェア 2023年5月号「特集6：Pythonで写真加工プログラムを作ろう」実装

対象ページ: p.096〜p.111（リスト1〜リスト13、および各バリエーション）

実行方法:
    ./venv/bin/python photo_editor/photo_editor.py

サンプル画像 (`giraffe.jpg`, `airplane.jpg`, `flower.jpg`, `airplane_noise.jpg`) が
`photo_editor/samples/` に存在しない場合は、動作確認用の合成画像を自動生成して実行します。
加工結果は `photo_editor/outputs/` に保存されます。
"""

from __future__ import annotations

import math
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = Path(__file__).resolve().parent
SAMPLES_DIR = BASE_DIR / "samples"
OUTPUTS_DIR = BASE_DIR / "outputs"


def ensure_sample_images(size: tuple[int, int] = (240, 180)) -> dict[str, Path]:
    """サンプル画像が存在しない場合、動作確認用の簡易RGB画像を生成して返す。"""
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    w, h = size

    giraffe_path = SAMPLES_DIR / "giraffe.jpg"
    airplane_path = SAMPLES_DIR / "airplane.jpg"
    flower_path = SAMPLES_DIR / "flower.jpg"
    airplane_noise_path = SAMPLES_DIR / "airplane_noise.jpg"

    if not giraffe_path.exists():
        img = Image.new("RGB", (w, h), (35, 55, 35))
        draw = ImageDraw.Draw(img)
        draw.rectangle([w // 3, h // 4, w * 2 // 3, h], fill=(180, 125, 60))
        draw.ellipse([w // 2 - 35, h // 5 - 15, w // 2 + 45, h // 5 + 40], fill=(205, 145, 70))
        for cx, cy in [(w // 2 - 15, h // 2), (w // 2 + 12, h // 2 + 25), (w // 2 - 8, h // 2 + 55)]:
            draw.ellipse([cx - 10, cy - 8, cx + 10, cy + 8], fill=(90, 50, 20))
        img.save(giraffe_path, quality=95)

    if not airplane_path.exists():
        yy, xx = np.mgrid[0:h, 0:w]
        arr = np.zeros((h, w, 3), dtype=np.uint8)
        # 空と滑走路のグラデーション
        sky_mask = yy < h * 0.65
        arr[:, :, 0] = np.where(sky_mask, 70 + yy // 3, 60)
        arr[:, :, 1] = np.where(sky_mask, 110 + yy // 3, 65)
        arr[:, :, 2] = np.where(sky_mask, 170 + yy // 4, 70)
        img = Image.fromarray(arr, mode="RGB")
        draw = ImageDraw.Draw(img)
        # 機体シルエット
        draw.ellipse([w // 2 - 22, h // 2 - 16, w // 2 + 22, h // 2 + 16], fill=(215, 220, 228))
        draw.polygon(
            [(w // 2 - 90, h // 2 + 4), (w // 2 - 18, h // 2 - 4), (w // 2 + 18, h // 2 - 4), (w // 2 + 90, h // 2 + 4)],
            fill=(195, 202, 212),
        )
        draw.rectangle([w // 2 - 4, h // 2 - 44, w // 2 + 4, h // 2 - 12], fill=(205, 210, 218))
        img.save(airplane_path, quality=95)

    if not flower_path.exists():
        yy, xx = np.mgrid[0:h, 0:w]
        arr = np.zeros((h, w, 3), dtype=np.uint8)
        arr[:, :, 0] = 20
        arr[:, :, 1] = 55
        arr[:, :, 2] = 28
        img = Image.fromarray(arr, mode="RGB")
        draw = ImageDraw.Draw(img)
        cx, cy = w // 2, h // 2
        for k in range(8):
            angle = k * math.pi / 4
            px = cx + int(45 * math.cos(angle))
            py = cy + int(45 * math.sin(angle))
            draw.ellipse([px - 22, py - 22, px + 22, py + 22], fill=(165, 95, 195))
        draw.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(235, 195, 65))
        img.save(flower_path, quality=95)

    if not airplane_noise_path.exists():
        base_img = Image.open(airplane_path).convert("RGB")
        noisy_img = list11_add_noise(base_img, seed=42)
        noisy_img.save(airplane_noise_path, quality=95)

    return {
        "giraffe": giraffe_path,
        "airplane": airplane_path,
        "flower": flower_path,
        "airplane_noise": airplane_noise_path,
    }


def list01_flip_horizontal(src_img: Image.Image) -> Image.Image:
    """リスト1 (p.096): 写真の左右を反転する。"""
    img_w, img_h = src_img.size
    dst_img = Image.new("RGB", (img_w, img_h))
    for y in range(img_h):
        for x in range(img_w):
            rgb = src_img.getpixel((x, y))
            dst_img.putpixel((img_w - 1 - x, y), rgb)
    return dst_img


def list02_wave_flag(src_img: Image.Image, wave_x: bool = False) -> Image.Image:
    """リスト2 (p.098-099): 写真を波状の旗の形に変形する。

    wave_x=True にすると p.099 の修正版（x座標もcosでずらす、穴あき発生）を実行する。
    """
    img_w, img_h = src_img.size
    dst_w = int(img_w * 1.5)
    dst_h = int(img_h * 1.5)
    dst_img = Image.new("RGB", (dst_w, dst_h), (255, 255, 255))

    sx = int((dst_w / 2) - (img_w / 2))
    sy = int((dst_h / 2) - (img_h / 2))

    a = 30
    f = 2
    w = (math.pi * 2) / (img_w / f)
    s = 0

    for y in range(img_h):
        for x in range(img_w):
            rgb = src_img.getpixel((x, y))
            dy = int(y + a * math.sin(w * x + s))
            if wave_x:
                dx = int(x + a * math.cos(w * y + s))
                dst_img.putpixel((dx + sx, dy + sy), rgb)
            else:
                dst_img.putpixel((x + sx, dy + sy), rgb)
    return dst_img


def list03_wave_flag_no_holes(src_img: Image.Image) -> Image.Image:
    """リスト3 (p.100): 逆写像を用いて穴が開かないように旗の形に変形する。

    補足: 誌面コードの `x = int(dx - a * math.cos(w*y+s))` は未定義の y を参照するため、
    逆写像として成立するよう `dy` を用いて算出しています。
    """
    img_w, img_h = src_img.size
    dst_w = int(img_w * 1.5)
    dst_h = int(img_h * 1.5)
    dst_img = Image.new("RGB", (dst_w, dst_h), (255, 255, 255))

    sx = int((dst_w / 2) - (img_w / 2))
    sy = int((dst_h / 2) - (img_h / 2))

    tmp_img = Image.new("RGB", (dst_w, dst_h), (255, 255, 255))
    for y in range(img_h):
        for x in range(img_w):
            rgb = src_img.getpixel((x, y))
            tmp_img.putpixel((x + sx, y + sy), rgb)

    a = 30
    f = 2
    w = (math.pi * 2) / (img_w / f)
    s = math.pi * 1.5

    for dy in range(dst_h):
        for dx in range(dst_w):
            x = int(dx - a * math.cos(w * dy + s))
            y = int(dy - a * math.sin(w * x + s))
            if 0 <= x < dst_w and 0 <= y < dst_h:
                rgb = tmp_img.getpixel((x, y))
                dst_img.putpixel((dx, dy), rgb)
    return dst_img


def list04_grayscale(src_img: Image.Image) -> Image.Image:
    """リスト4 (p.101): RGB平均値でモノクロ化する。"""
    img_w, img_h = src_img.size
    dst_img = Image.new("RGB", (img_w, img_h))
    for y in range(img_h):
        for x in range(img_w):
            r, g, b = src_img.getpixel((x, y))
            lv = int((r + g + b) / 3)
            dst_img.putpixel((x, y), (lv, lv, lv))
    return dst_img


def list05_brighten_add(src_img: Image.Image, delta: int = 50) -> Image.Image:
    """リスト5 (p.101): 全ピクセルのR, G, B値にdeltaを加算する。"""
    img_w, img_h = src_img.size
    dst_img = Image.new("RGB", (img_w, img_h))
    for y in range(img_h):
        for x in range(img_w):
            r, g, b = src_img.getpixel((x, y))
            r = min(255, r + delta)
            g = min(255, g + delta)
            b = min(255, b + delta)
            dst_img.putpixel((x, y), (r, g, b))
    return dst_img


def gamma(r: float, x: float) -> int:
    """リスト6/7 (p.103-104): ガンマ補正関数 y = (x/255)**(1/r) * 255。"""
    return int((x / 255) ** (1 / r) * 255)


def list06_gamma_correction(src_img: Image.Image, r_val: float = 1.8) -> Image.Image:
    """リスト6 (p.103): ガンマ補正を使って写真を明るくする。"""
    img_w, img_h = src_img.size
    dst_img = Image.new("RGB", (img_w, img_h))
    for y in range(img_h):
        for x in range(img_w):
            r, g, b = src_img.getpixel((x, y))
            dst_img.putpixel((x, y), (gamma(r_val, r), gamma(r_val, g), gamma(r_val, b)))
    return dst_img


def list07_hsv_style(src_img: Image.Image, mode: str = "retro") -> Image.Image:
    """リスト7 (p.104): HSV色空間でレトロ・ビビッド・セピア風に加工する。"""
    img_w, img_h = src_img.size
    src_hsv = src_img.convert("HSV")
    dst_hsv = Image.new("HSV", (img_w, img_h))

    for y in range(img_h):
        for x in range(img_w):
            h, s, v = src_hsv.getpixel((x, y))
            if mode == "retro":
                s = gamma(0.5, s)
                v = gamma(1.5, v)
            elif mode == "vivid":
                s = gamma(1.5, s)
                v = gamma(1.5, v)
            elif mode == "sepia":
                h = 28
                s = 45
            else:
                raise ValueError(f"Unknown HSV mode: {mode}")
            dst_hsv.putpixel((x, y), (h, s, v))
    return dst_hsv.convert("RGB")


def list08_color_filter_loop(
    src_img: Image.Image,
    col: tuple[int, int, int] = (255, 128, 128),
) -> Image.Image:
    """リスト8 (p.105): 2重forループでフィルタ色を加算する（暖色/寒色）。"""
    img_w, img_h = src_img.size
    dst_img = Image.new("RGB", (img_w, img_h))
    for y in range(img_h):
        for x in range(img_w):
            rgb = src_img.getpixel((x, y))
            r = int((rgb[0] * 0.9) + (col[0] * 0.1))
            g = int((rgb[1] * 0.9) + (col[1] * 0.1))
            b = int((rgb[2] * 0.9) + (col[2] * 0.1))
            dst_img.putpixel((x, y), (r, g, b))
    return dst_img


def list09_color_filter_numpy(
    src_img: Image.Image,
    col: tuple[int, int, int] = (255, 128, 128),
) -> Image.Image:
    """リスト9 (p.106): NumPyベクトル演算でリスト8と同じフィルタ色加算を行う。"""
    img_w, img_h = src_img.size
    src_arr = np.array(src_img)
    dst_arr = np.zeros((img_h, img_w, 3)).astype(np.uint8)
    dst_arr[:, :, 0] = (src_arr[:, :, 0] * 0.9) + (col[0] * 0.1)
    dst_arr[:, :, 1] = (src_arr[:, :, 1] * 0.9) + (col[1] * 0.1)
    dst_arr[:, :, 2] = (src_arr[:, :, 2] * 0.9) + (col[2] * 0.1)
    return Image.fromarray(dst_arr)


def list10_multiple_exposure(
    src_img1: Image.Image,
    src_img2: Image.Image,
    w1: float = 0.5,
    w2: float = 0.5,
) -> Image.Image:
    """リスト10 (p.107): 2枚の画像を重み付け合成（多重露光）する。"""
    img_w, img_h = src_img1.size
    src_arr1 = np.array(src_img1)
    src_arr2 = np.array(src_img2)
    dst_arr = np.zeros((img_h, img_w, 3)).astype(np.uint8)
    dst_arr[:, :, 0] = (src_arr1[:, :, 0] * w1) + (src_arr2[:, :, 0] * w2)
    dst_arr[:, :, 1] = (src_arr1[:, :, 1] * w1) + (src_arr2[:, :, 1] * w2)
    dst_arr[:, :, 2] = (src_arr1[:, :, 2] * w1) + (src_arr2[:, :, 2] * w2)
    return Image.fromarray(dst_arr)


def list11_add_noise(src_img: Image.Image, seed: int | None = None) -> Image.Image:
    """リスト11 (p.108): -40〜40の乱数を加算してざらざら加工を行う。"""
    img_w, img_h = src_img.size
    src_arr = np.array(src_img, dtype=np.int16)
    dst_arr = np.zeros((img_h, img_w, 3), dtype=np.int16)
    rng = np.random.default_rng(seed)
    rnd = rng.integers(-40, 40, size=(img_h, img_w))
    dst_arr[:, :, 0] = src_arr[:, :, 0] + rnd
    dst_arr[:, :, 1] = src_arr[:, :, 1] + rnd
    dst_arr[:, :, 2] = src_arr[:, :, 2] + rnd
    dst_arr = np.clip(dst_arr, 0, 255).astype(np.uint8)
    return Image.fromarray(dst_arr)


def list12_smoothing_loop(src_img: Image.Image, sz: int = 3) -> Image.Image:
    """リスト12 (p.109): 2重forループによる平均化フィルタ（平滑化）。"""
    img_w, img_h = src_img.size
    dst_img = Image.new("RGB", (img_w, img_h), (255, 255, 255))
    d = int(sz / 2)

    for y in range(d, img_h - d):
        for x in range(d, img_w - d):
            r = 0
            g = 0
            b = 0
            for j in range(-d, d + 1):
                for i in range(-d, d + 1):
                    rgb = src_img.getpixel((x + i, y + j))
                    r += rgb[0]
                    g += rgb[1]
                    b += rgb[2]
            denom = sz * sz
            dst_img.putpixel((x, y), (int(r / denom), int(g / denom), int(b / denom)))
    return dst_img


def list13_kernel_filter_numpy(
    src_img: Image.Image,
    sz: int = 9,
    motion_blur: bool = False,
) -> Image.Image:
    """リスト13 (p.110-111): 局所オペレータ（NumPyカーネル）で平滑化・モーションブラーを行う。"""
    img_w, img_h = src_img.size
    d = int(sz / 2)

    k = np.zeros((sz, sz))
    for i in range(sz):
        for j in range(sz):
            if motion_blur:
                if i == j:
                    k[i, j] = 1 / sz
            else:
                k[i, j] = 1 / (sz * sz)

    src_arr = np.array(src_img)
    dst_img = Image.new("RGB", (img_w, img_h), (255, 255, 255))

    for y in range(d, img_h - d):
        for x in range(d, img_w - d):
            rgb = src_arr[y - d : y + d + 1, x - d : x + d + 1, :]
            r = int(np.sum(rgb[:, :, 0] * k))
            g = int(np.sum(rgb[:, :, 1] * k))
            b = int(np.sum(rgb[:, :, 2] * k))
            dst_img.putpixel((x, y), (r, g, b))
    return dst_img


def main() -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    paths = ensure_sample_images()

    giraffe = Image.open(paths["giraffe"]).convert("RGB")
    airplane = Image.open(paths["airplane"]).convert("RGB")
    flower = Image.open(paths["flower"]).convert("RGB")
    airplane_noise = Image.open(paths["airplane_noise"]).convert("RGB")

    # リスト1〜4
    list01_flip_horizontal(giraffe).save(OUTPUTS_DIR / "list01_flip.png")
    list02_wave_flag(giraffe, wave_x=False).save(OUTPUTS_DIR / "list02_wave_y.png")
    list02_wave_flag(giraffe, wave_x=True).save(OUTPUTS_DIR / "list02_wave_xy_holes.png")
    list03_wave_flag_no_holes(giraffe).save(OUTPUTS_DIR / "list03_wave_no_holes.png")
    list04_grayscale(giraffe).save(OUTPUTS_DIR / "list04_grayscale.png")

    # リスト5〜7
    list05_brighten_add(airplane, delta=50).save(OUTPUTS_DIR / "list05_brighten_add.png")
    list06_gamma_correction(airplane, r_val=1.8).save(OUTPUTS_DIR / "list06_gamma.png")
    list07_hsv_style(airplane, mode="retro").save(OUTPUTS_DIR / "list07_retro.png")
    list07_hsv_style(airplane, mode="vivid").save(OUTPUTS_DIR / "list07_vivid.png")
    list07_hsv_style(airplane, mode="sepia").save(OUTPUTS_DIR / "list07_sepia.png")

    # リスト8〜9（処理速度比較）
    t0 = time.perf_counter()
    list08_color_filter_loop(airplane, col=(255, 128, 128)).save(OUTPUTS_DIR / "list08_warm_loop.png")
    t_list08 = time.perf_counter() - t0
    list08_color_filter_loop(airplane, col=(0, 128, 255)).save(OUTPUTS_DIR / "list08_cool_loop.png")

    t0 = time.perf_counter()
    list09_color_filter_numpy(airplane, col=(255, 128, 128)).save(OUTPUTS_DIR / "list09_warm_numpy.png")
    t_list09 = time.perf_counter() - t0

    # リスト10
    list10_multiple_exposure(giraffe, flower, w1=0.5, w2=0.5).save(OUTPUTS_DIR / "list10_exposure_50_50.png")
    list10_multiple_exposure(giraffe, flower, w1=0.7, w2=0.3).save(OUTPUTS_DIR / "list10_exposure_70_30.png")

    # リスト11
    list11_add_noise(airplane, seed=42).save(OUTPUTS_DIR / "list11_noise.png")

    # リスト12〜13（処理速度比較）
    t0 = time.perf_counter()
    list12_smoothing_loop(airplane_noise, sz=3).save(OUTPUTS_DIR / "list12_smooth_sz3.png")
    t_list12 = time.perf_counter() - t0

    t0 = time.perf_counter()
    list13_kernel_filter_numpy(airplane_noise, sz=9, motion_blur=False).save(OUTPUTS_DIR / "list13_smooth_sz9_numpy.png")
    t_list13 = time.perf_counter() - t0

    list13_kernel_filter_numpy(airplane_noise, sz=9, motion_blur=True).save(OUTPUTS_DIR / "list13_motion_blur.png")

    print("=== Photo Editor (Listings 1-13) Completed ===")
    print(f"Color filter (warm): list08 loop = {t_list08 * 1000:.2f} ms, list09 numpy = {t_list09 * 1000:.2f} ms")
    print(f"Smoothing filter   : list12 (sz=3 loop) = {t_list12 * 1000:.2f} ms, list13 (sz=9 numpy) = {t_list13 * 1000:.2f} ms")
    print(f"Saved {len(list(OUTPUTS_DIR.glob('*.png')))} output images to: {OUTPUTS_DIR}")


if __name__ == "__main__":
    main()
