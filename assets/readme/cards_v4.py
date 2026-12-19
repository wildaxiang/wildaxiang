"""以 V3 原稿为底，仅重排左侧标题并绘制缺少的手写字。"""
from pathlib import Path
from random import Random
from math import hypot
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
# 以 900×300 为排版坐标；每笔由 100 格字框中的折线控制。
K = 2172 / 900
GLYPHS = {
    '的':'23,4 14,24/5,26 7,84/5,27 37,23 36,80/8,51 35,48/8,79 35,75/59,5 51,25 40,42/52,26 92,21 90,59 84,84 77,94 62,86/53,47 67,61',
    '自':'49,5 35,20/18,22 17,92/18,22 80,17 77,91/20,43 68,39/20,63 69,59/19,86 76,82',
    '媒':'24,4 11,59 39,79/3,35 41,28/34,25 30,56 21,75 5,91/41,20 94,15/52,6 52,46/82,4 80,45/53,33 80,29/51,47 81,43/42,63 94,57/67,47 66,94/65,61 53,77 37,90/69,61 82,75 97,84',
    '体':'31,6 18,29 3,47/21,29 20,93/34,32 94,25/64,4 63,94/61,31 46,55 28,75/68,31 80,50 97,66/43,72 79,69',
    '工':'17,23 83,17/51,22 50,77/5,82 94,75',
    '作':'32,6 18,30 3,47/21,29 20,91/58,5 47,25 32,43/49,27 94,22/60,27 59,94/60,49 88,45/61,72 92,68',
    '台':'45,4 29,25 11,41 78,33/66,15 92,43/19,56 22,94/19,56 82,51 77,89/22,89 77,85',
    '你':'31,6 17,30 4,45/20,31 20,92/55,5 47,25 34,40/49,25 93,20 84,37/64,36 63,88 59,94 48,86/46,49 29,77/79,47 94,72',
    '专':'18,24 82,18/4,45 95,38/49,4 32,63 79,57 57,81/34,73 72,95',
    '属':'19,13 87,8 84,26 19,30/19,13 18,54 13,78 5,92/80,32 58,38 32,40/32,46 32,60 81,56 82,43 32,46/24,71 25,94/25,70 92,65 91,92 82,89/56,39 55,82/38,84 73,79/70,74 77,85',
    '视':'16,5 27,16/4,32 35,26 21,49 4,64/21,47 21,94/24,51 37,62/45,15 45,61/45,16 86,10 84,58/66,27 61,61 51,79 34,93/68,58 68,85 73,90 92,88 96,73',
    '觉':'17,11 26,22/43,5 50,19/79,4 66,23/10,29 5,44/10,29 93,24 88,39/27,42 27,69/27,42 74,38 74,66/50,52 44,74 32,86 8,94/57,65 57,84 63,90 89,88 94,75',
    'A':'0,84 26,27 45,2 50,7 57,81/5,57 65,49',
    'x':'1,38 34,78/37,34 0,82', 'i':'12,39 6,76 10,80/16,15 17,13',
    'a':'39,41 32,35 21,36 8,47 2,64 3,74 11,77 24,68 39,42/40,37 33,70 35,78 43,74',
    'n':'9,37 1,79 15,55 31,38 39,36 40,46 33,69 35,77 44,72',
    'g':'40,41 33,35 21,38 8,49 1,64 3,75 12,77 27,65 41,38 34,81 27,99 16,110 6,111 -4,104',
    'I':'7,17 45,13/27,18 24,84/4,86 42,82',
}


def letter(draw, char, x, y, size, weight):
    # 用长短不一的蜡笔触点模拟露白与不规则收笔。
    rng = Random(char + str(x))
    for stroke in GLYPHS[char].split('/'):
        points = []
        for pair in stroke.split():
            u, v = map(int, pair.split(','))
            lean = .24 if char.isascii() else .105
            points.append(((x + (u + (50-v)*lean)*size/100)*K, (y+v*size/100)*K))
        r = size*K*weight/2
        for (a,b),(c,d) in zip(points,points[1:]):
            count = max(1,round(hypot(c-a,d-b)))
            for i in range(count+1):
                t = i/count
                px,py = a+t*(c-a), b+t*(d-b)
                for _ in range(2):
                    dx,dy = rng.uniform(-.32,.32)*r,rng.uniform(-.32,.32)*r
                    w = r*rng.uniform(.56,.86)
                    shade = rng.randrange(6,37)
                    draw.ellipse((px+dx-w,py+dy-w,px+dx+w,py+dy+w),fill=(shade,)*3)
                for _ in range(5):
                    u,v = px+rng.uniform(-1.23,1.23)*r,py+rng.uniform(-1.23,1.23)*r
                    shade = rng.choice([22,44,83,142,225])
                    draw.line((u,v,u+1,v-1),fill=(shade,)*3,width=1)


def box(*args):
    return tuple(round(n*K) for n in args)


def card(name):
    im = Image.open(ROOT / f'{name}-card-v3-master.png').convert('RGB')
    assert im.size == (2172,724)
    return im


def axiang(work, design):
    # 沿用「野生设计师」的前两个字，补绘阿象和副标题。
    GLYPHS.update({
        '创':'30,5 16,26 3,39/29,8 53,31/14,43 45,38 42,62 38,66 28,62/14,43 14,83 20,89 47,86 50,73/64,22 64,66/86,6 86,87 81,93 67,87',
        '档':'4,35 39,29/24,6 24,94/23,36 13,57 2,72/26,42 39,54/66,4 66,39/44,16 53,31/89,12 78,29/44,44 91,39 90,90/48,66 88,62/39,90 90,86',
        '案':'45,3 52,11/11,17 7,31/11,17 91,13 87,25/5,34 95,29/46,21 29,42 81,56/72,31 60,44 42,52 13,58/8,69 93,63/51,56 51,94/44,68 28,80 5,90/57,67 75,80 96,86',
    })
    work.paste(design.crop(box(68,121,212,193)),box(52,121))
    draw = ImageDraw.Draw(work)
    for i,char in enumerate('自媒体工作台创作档案'):
        letter(draw,char,53+31*i+(22 if i>=6 else 0),225-i*.37,29,.095)
    draw.ellipse(box(245,234,251,240),fill='#242424')


def redraw_name(work, design):
    # 取「生」的底横作笔刷，按笔画角度与轻重落笔，保留原稿的干笔纹理。
    from math import atan2, degrees
    from PIL import ImageChops
    brush = design.crop((365,406,512,453)).rotate(-7, Image.Resampling.BICUBIC, fillcolor='white').crop((0,10,147,35))
    work.paste('white',box(197,119,353,193))
    strokes = {
        '阿': [(12,17,3,94,10),(12,17,36,10,9),(36,10,18,39,8),(18,39,28,51,8),(28,51,24,65,8),(24,65,12,62,7),(41,19,97,9,10),(80,14,75,91,11),(75,91,57,85,9),(40,39,38,68,8),(40,39,62,33,8),(62,33,58,62,8),(38,66,58,62,9)],
        '象': [(43,5,8,32,9),(35,16,72,8,9),(72,8,54,27,9),(21,31,20,49,8),(21,31,85,22,9),(85,22,78,42,9),(20,49,78,42,8),(53,28,46,45,8),(46,45,5,62,8),(39,50,53,60,8),(53,60,57,75,9),(57,75,50,95,10),(50,95,34,88,8),(46,58,9,75,7),(51,68,2,91,8),(84,48,60,64,8),(59,63,94,86,10)]
    }
    for char,x,y in [('阿',205,122),('象',281,119)]:
        for i,(u,v,p,q,w) in enumerate(strokes[char]):
            nib = brush.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if i%2 else brush
            stamp = nib.resize(box(.7*hypot(p-u,q-v)+5,w),Image.Resampling.LANCZOS)
            stamp = stamp.rotate(-degrees(atan2(q-v,p-u)),Image.Resampling.BICUBIC,expand=True,fillcolor='white')
            a,b = box(x+.35*(u+p),y+.35*(v+q))
            a,b = a-stamp.width//2,b-stamp.height//2
            area = (a,b,a+stamp.width,b+stamp.height)
            work.paste(ImageChops.darker(work.crop(area),stamp),area)


def build():
    work, design = card('creator-workspace'), card('wild-designer')
    base = work.copy()
    draw = ImageDraw.Draw(work)
    draw.rectangle(box(40,23,378,268),fill='white')
    for char,x,y in zip('Axiang',[207,249,278,293,324,355],[54,53,52,51,50,49]):
        letter(draw,char,x,y,59,.092)
    work.paste(design.crop(box(64,46,228,118)).resize(box(152,67),Image.Resampling.LANCZOS),box(47,49))
    axiang(work, design)
    work.paste(base.crop(box(48,202,369,224)),box(48,196))
    redraw_name(work, design)
    work.resize((1800,600),Image.Resampling.LANCZOS).save(ROOT / 'wild-axiang-card-v7.webp',quality=95)
    draw = ImageDraw.Draw(design)
    draw.rectangle(box(54,217,410,268),fill='white')
    for char,x in zip('你的专属AI视觉',[72,106,140,174,216,241,269,303]):
        letter(draw,char,x,224,32,.093)
    # 复用标题中的“设计师”手写原字。
    design.paste(design.crop(box(214,123,422,195)).resize(box(104,36),Image.Resampling.LANCZOS),box(335,222))
    design.resize((1800,600),Image.Resampling.LANCZOS).save(ROOT / 'wild-designer-card-v4.webp',quality=95)


if __name__ == '__main__':
    build()
