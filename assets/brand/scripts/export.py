"""从定稿母稿导出应用图与编号总览；不请求生图服务。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parents[1]
ITEMS = [
 ('01 头像','01-avatar','applications',(1080,1080)),
 ('02 主页横幅','02-x-banner','applications',(1500,500)),
 ('03 有字封面','03-article-cover','applications',(900,383)),
 ('04 无字封面','04-wordless-cover','applications',(2000,800)),
 ('05 观点插画','05-opinion','applications',(1080,720)),
 ('06 步骤插画','06-steps','applications',(1080,720)),
 ('07 角色转面','07-turnaround','character',None),
 ('08 站立','08-standing','character',None),
 ('09 朝左迈步','09-walking-left','character',None),
 ('10 坐姿思考','10-thinking','character',None),
 ('11 展示','11-presenting','character',None),
]
def main():
    board=Image.new('RGB',(2400,3000),'#eeeeee')
    draw=ImageDraw.Draw(board)
    title=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',28)
    path_font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',17)
    for i,(label,key,folder,size) in enumerate(ITEMS):
        with Image.open(R/'masters'/(key+'.png')) as source:
            im=source.convert('RGBA')
        bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);im=bg.convert('RGB')
        if size:
            im.thumbnail(size,Image.Resampling.LANCZOS)
            canvas=Image.new('RGB',size,'white')
            canvas.paste(im,((size[0]-im.width)//2,(size[1]-im.height)//2));im=canvas
        relative=f'{folder}/{key}.png'
        im.save(R/relative)
        im.thumbnail((740,610),Image.Resampling.LANCZOS)
        card=Image.new('RGB',(750,620),'white')
        card.paste(im,((750-im.width)//2,(620-im.height)//2))
        x=i%3*800;y=i//3*750
        draw.text((x+25,y+18),label,font=title,fill='#202020')
        draw.text((x+25,y+62),relative,font=path_font,fill='#555555')
        board.paste(card,(x+25,y+105))
    board.save(R/'总览.png')
if __name__=='__main__':main()
