"""从参考编辑母稿导出 V3 网页版，不调用生成服务、不覆盖历史版本。"""
from pathlib import Path
try:
    from PIL import Image
except ModuleNotFoundError:
    raise SystemExit("缺少 Pillow，请使用已安装 Pillow 的 Python 环境。")

ROOT = Path(__file__).resolve().parent
for name in ("creator-workspace", "wild-designer"):
    source = ROOT / f"{name}-card-v3-master.png"
    with Image.open(source) as image:
        if image.width != image.height * 3:
            raise SystemExit(f"母稿不是预期的 3:1，请人工检查：{source.name} {image.size}")
        image.convert("RGB").resize((1800, 600), Image.Resampling.LANCZOS).save(
            ROOT / f"{name}-card-v3.webp", quality=94
        )
