"""Üzgün Pabblo ikonu (uygulamaya girilmeyince ana ekranda görünür) ve widget yüzleri."""
import os
from PIL import Image, ImageDraw, ImageEnhance

SRC = 'www/icon-maskable-512.png'
BODY = (124, 224, 74)


def leaf(size, angle, color):
    L = Image.new('RGBA', size, (0, 0, 0, 0))
    ImageDraw.Draw(L).ellipse([0, size[1] // 4, size[0] - 1, size[1] * 3 // 4], fill=color)
    return L.rotate(angle, resample=Image.BICUBIC, expand=True)


def sad_icon(src):
    S = 4  # süper örnekleme
    base = src.convert('RGB')
    big = base.resize((512 * S, 512 * S), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    s = lambda *v: [x * S for x in v]
    ink = (32, 26, 74)
    # filizi sil (arka plan dikey gradyan: aynı satırın kenar rengiyle boya)
    for y in range(96 * S, 162 * S):
        d.line([(186 * S, y), (326 * S, y)], fill=big.getpixel((30 * S, y)))
    # gülümsemeyi sil, üzgün ağız
    d.rectangle(s(218, 300, 296, 330), fill=BODY)
    d.arc(s(232, 314, 282, 352), start=205, end=335, fill=ink, width=6 * S)
    # üzgün kaşlar (iç uçlar yukarıda)
    d.line(s(180, 246, 210, 234), fill=ink, width=6 * S)
    d.line(s(332, 246, 302, 234), fill=ink, width=6 * S)
    # gözyaşı
    d.ellipse(s(191, 294, 209, 316), fill=(110, 190, 255))
    d.polygon(s(193, 301, 200, 284, 207, 301), fill=(110, 190, 255))
    out = big.convert('RGBA')
    # sarkık filiz
    g = (20, 168, 74, 255)
    ImageDraw.Draw(out).line(s(256, 166, 256, 134), fill=g, width=7 * S)
    lw = (60 * S, 30 * S)
    l1 = leaf(lw, 28, g); out.alpha_composite(l1, (200 * S, 122 * S))
    l2 = leaf(lw, -28, g); out.alpha_composite(l2, (252 * S, 122 * S))
    out = out.resize((512, 512), Image.LANCZOS).convert('RGB')
    return ImageEnhance.Color(out).enhance(0.72).convert('RGBA')


if __name__ == '__main__':
    src = Image.open(SRC)
    sad = Image.open('www/icon-sad-512.png').convert('RGBA') if os.path.exists('www/icon-sad-512.png') else sad_icon(src)
    os.makedirs('www', exist_ok=True)
    res = 'android/app/src/main/res'
    if os.path.isdir(res):
        from PIL import ImageDraw as D
        fg = {'mdpi': 108, 'hdpi': 162, 'xhdpi': 216, 'xxhdpi': 324, 'xxxhdpi': 432}
        lg = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
        for k in fg:
            p = f'{res}/mipmap-{k}'
            os.makedirs(p, exist_ok=True)
            sad.resize((fg[k], fg[k]), Image.LANCZOS).save(f'{p}/ic_sad_foreground.png')
            n = lg[k]
            b = sad.resize((n, n), Image.LANCZOS)
            m = Image.new('L', (n * 4, n * 4), 0)
            D.Draw(m).rounded_rectangle([0, 0, n * 4 - 1, n * 4 - 1], radius=n * 4 // 5, fill=255)
            sq = Image.new('RGBA', (n, n), (0, 0, 0, 0)); sq.paste(b, (0, 0), m.resize((n, n), Image.LANCZOS)); sq.save(f'{p}/ic_sad.png')
            rm = Image.new('L', (n * 4, n * 4), 0)
            D.Draw(rm).ellipse([0, 0, n * 4 - 1, n * 4 - 1], fill=255)
            rd = Image.new('RGBA', (n, n), (0, 0, 0, 0)); rd.paste(b, (0, 0), rm.resize((n, n), Image.LANCZOS)); rd.save(f'{p}/ic_sad_round.png')
        os.makedirs(f'{res}/mipmap-anydpi-v26', exist_ok=True)
        for name in ('ic_sad', 'ic_sad_round'):
            open(f'{res}/mipmap-anydpi-v26/{name}.xml', 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@color/ic_launcher_background"/>\n    <foreground android:drawable="@mipmap/ic_sad_foreground"/>\n</adaptive-icon>\n')
        os.makedirs(f'{res}/drawable-nodpi', exist_ok=True)
        sad.resize((160, 160), Image.LANCZOS).save(f'{res}/drawable-nodpi/pabblo_face_sad.png')
    else:
        sad.save('/tmp/pabblo-sad.png')
    print('moods ok')


def notif_icon(n):
    """Bildirim çubuğu için beyaz Pabblo silueti (Android tek renk ister)."""
    S = 8
    W = n * S
    im = Image.new('L', (W, W), 0)
    d = ImageDraw.Draw(im)
    u = W / 24.0
    q = lambda *v: [x * u for x in v]
    d.ellipse(q(3.5, 7, 20.5, 22.5), fill=255)          # gövde
    d.line(q(12, 7.5, 12, 4), fill=255, width=int(1.6 * u))  # filiz
    d.ellipse(q(6.5, 2, 12, 5.2), fill=255)
    d.ellipse(q(12, 2, 17.5, 5.2), fill=255)
    d.ellipse(q(8, 12.5, 10.2, 15.2), fill=0)            # gözler
    d.ellipse(q(13.8, 12.5, 16, 15.2), fill=0)
    d.arc(q(9.5, 14.5, 14.5, 18.5), start=20, end=160, fill=0, width=int(1.2 * u))  # gülümseme
    a = im.resize((n, n), Image.LANCZOS)
    out = Image.new('RGBA', (n, n), (255, 255, 255, 0))
    out.putalpha(a)
    return out


if __name__ == '__main__':
    res = 'android/app/src/main/res'
    if os.path.isdir(res):
        for k, n in {'mdpi': 24, 'hdpi': 36, 'xhdpi': 48, 'xxhdpi': 72, 'xxxhdpi': 96}.items():
            os.makedirs(f'{res}/drawable-{k}', exist_ok=True)
            notif_icon(n).save(f'{res}/drawable-{k}/ic_stat_pabblo.png')
        print('notif icon ok')
    else:
        notif_icon(96).save('/tmp/ic_stat.png')
