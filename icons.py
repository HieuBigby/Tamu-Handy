"""Bộ icon riêng của Tamu-Handy: hình đặc hai màu, viền dày bo tròn. Vẽ trên ô 24x24."""
from PIL import Image, ImageDraw

SIZE, K = 24, 8                # vẽ to gấp 8 rồi thu nhỏ


def draw(name, line, fill, back):
    """line = màu viền, fill = màu ruột, back = màu nền phía sau."""
    img = Image.new("RGBA", (SIZE * K, SIZE * K))
    d = ImageDraw.Draw(img)

    def dot(x, y, r, color):
        d.ellipse([v * K for v in (x - r, y - r, x + r, y + r)], color)

    def stroke(points, color, width):
        d.line([(x * K, y * K) for x, y in points], color, round(width * K), "curve")
        for x, y in points:
            dot(x, y, width / 2, color)

    def box(x1, y1, x2, y2, r, color):
        d.rounded_rectangle([v * K for v in (x1, y1, x2, y2)], r * K, color)

    if name == "general":                      # hai thanh trượt
        for y, x in ((7.5, 15.5), (16.5, 8.5)):
            stroke([(3, y), (21, y)], line, 2.2)
            dot(x, y, 4.3, line)
            dot(x, y, 2.4, fill)
    elif name == "commands":                   # bong bóng lời nói có sóng âm
        for grow, color in ((0, line), (2, fill)):
            d.polygon([(x * K, y * K) for x, y in ((5.5 + grow * 0.8, 14), (14 - grow, 14), (5.5 + grow * 0.8, 22.3 - grow * 2))], color)
            box(1.5 + grow, 2.5 + grow, 22.5 - grow, 18 - grow, 5.5 - grow, color)
        for x, h in ((8, 1.6), (12, 3.2), (16, 1.6)):
            stroke([(x, 10.2 - h), (x, 10.2 + h)], line, 2)
    elif name == "clean":                      # cục tẩy đang xoá một dòng chữ
        stroke([(13, 21), (21, 21)], line, 2.2)
        part = Image.new("RGBA", img.size)
        p = ImageDraw.Draw(part)
        p.rounded_rectangle([v * K for v in (2, 6.2, 22, 16.2)], 3 * K, line)
        p.rounded_rectangle([v * K for v in (4, 8.2, 20, 14.2)], 1.4 * K, fill)
        p.rectangle([v * K for v in (9.4, 7, 20.2, 15.4)], line)
        p.rounded_rectangle([v * K for v in (11, 8.2, 20, 14.2)], 1.4 * K, back)
        img.alpha_composite(part.rotate(45, Image.BICUBIC, center=(12 * K, 11.2 * K)))
    else:                                      # trái tim
        for r, color in ((0, line), (2, fill)):
            for x in (7.4, 16.6):
                dot(x, 9, 5.9 - r, color)
            low, side = 21.6 - r * 1.45, 4.17 - r * 0.72
            d.polygon([(a * K, b * K) for a, b in ((7.4 - side, 9 + side), (12, 5.5 + r), (16.6 + side, 9 + side), (12, low))], color)
    return img.resize((SIZE, SIZE), Image.LANCZOS)
