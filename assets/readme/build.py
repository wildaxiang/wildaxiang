"""导出 README 配图与真实作品展示，不上传、不调用生成服务。"""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def fit_image(path, size):
    with Image.open(path) as source:
        image = source.convert("RGB")
    image.thumbnail(size, Image.Resampling.LANCZOS)
    return image


def sketch_frame(draw, box, radius=12, seed=1, color="#5d6265"):
    """沿圆角矩形细分路径，加入小幅起伏和稀疏颗粒断口。"""
    rng = random.Random(seed)
    left, top, right, bottom = box
    points = []
    corners = [
        (right - radius, top + radius, -90),
        (right - radius, bottom - radius, 0),
        (left + radius, bottom - radius, 90),
        (left + radius, top + radius, 180),
    ]
    for cx, cy, angle in corners:
        for step in range(17):
            theta = math.radians(angle + step * 90 / 16)
            points.append((cx + radius * math.cos(theta), cy + radius * math.sin(theta)))
    points.append(points[0])
    for start, end in zip(points, points[1:]):
        length = math.dist(start, end)
        count = max(1, int(length / 4))
        path = []
        for i in range(count + 1):
            t = i / count
            path.append((start[0] + (end[0] - start[0]) * t + rng.uniform(-0.65, 0.65),
                         start[1] + (end[1] - start[1]) * t + rng.uniform(-0.65, 0.65)))
        draw.line(path, fill=color, width=3)
        for x, y in path[1::4]:
            if rng.random() < 0.3:
                draw.point((round(x), round(y)), fill="#eeeeee")


def project_cards():
    """同规格轻边框项目卡；文字本地排版，插画不重画。"""
    chinese = "/System/Library/Fonts/STHeiti Medium.ttc"
    english = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
    base = ROOT / "assets/brand/applications"

    def canvas():
        board = Image.new("RGB", (1800, 620), "white")
        draw = ImageDraw.Draw(board)
        # 固定种子的细蜡笔线：整体规整，轻微起伏，不用夸张抖动冒充手绘。
        sketch_frame(draw, (28, 30, 1772, 590), radius=30, seed=8)
        return board, draw

    def place(board, image, box):
        x, y, width, height = box
        image = image.copy()
        image.thumbnail((width, height), Image.Resampling.LANCZOS)
        board.paste(image, (x + (width - image.width) // 2, y + (height - image.height) // 2))

    board, draw = canvas()
    draw.text((105, 135), "创作空间", font=ImageFont.truetype(chinese, 32), fill="#66727b")
    draw.text((100, 218), "把想法写成作品", font=ImageFont.truetype(chinese, 76), fill="#222222")
    draw.line([(105, 327), (166, 325), (229, 327)], fill="#82a8c6", width=7)
    draw.text((105, 366), "灵感 · 素材 · 稿件", font=ImageFont.truetype(chinese, 35), fill="#536574")
    # 直接在内存裁切母稿，不落盘中间图，也不反复压缩。
    with Image.open(HERE / "ideas-to-first-work-master.png") as source:
        image = source.convert("RGB")
    image = image.crop((0, round(image.height * 0.19), image.width, round(image.height * 0.88)))
    place(board, image, (790, 145, 880, 330))
    board.save(HERE / "creator-workspace-card.webp", quality=94)

    board, draw = canvas()
    draw.text((100, 180), "Wild Designer", font=ImageFont.truetype(english, 79), fill="#222222")
    draw.text((105, 285), "野生设计师", font=ImageFont.truetype(chinese, 43), fill="#222222")
    draw.line([(105, 357), (167, 355), (229, 357)], fill="#82a8c6", width=7)
    draw.text((105, 390), "头像 · 封面 · 配图", font=ImageFont.truetype(chinese, 35), fill="#536574")
    # 主作品纸与头像小样组成一个整体；相交区仅为纸边，避免遮挡作品。
    draw.rectangle((960, 192, 1655, 495), fill="white")
    cover = fit_image(base / "04-wordless-cover.png", (2000, 800))
    place(board, cover, (980, 213, 655, 262))
    sketch_frame(draw, (960, 192, 1655, 495), radius=8, seed=12, color="#9b9fa1")
    draw.rounded_rectangle((825, 115, 1065, 355), radius=8, fill="white")
    avatar = fit_image(base / "01-avatar.png", (600, 600))
    place(board, avatar, (846, 136, 198, 198))
    sketch_frame(draw, (825, 115, 1065, 355), radius=8, seed=23, color="#747c81")
    board.save(HERE / "wild-designer-card.webp", quality=94)


if __name__ == "__main__":
    project_cards()
