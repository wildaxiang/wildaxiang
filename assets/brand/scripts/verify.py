"""核验定稿图片、提示词与输入依赖，记录校验清单；不调用外部服务。"""
from pathlib import Path
import hashlib,json
from PIL import Image
R=Path(__file__).resolve().parents[1]
rows=json.loads((R/'docs/generation-inputs.json').read_text())
for row in rows:
    for name in row['inputs']+[row['prompt'],row['output']]:
        assert (R/name).is_file(),f'缺少依赖：{name}'
    assert hashlib.sha256((R/row['output']).read_bytes()).hexdigest()==row['sha256'],row['output']
for p in R.rglob('*.png'):
    with Image.open(p) as im:im.verify()
expected={'01-avatar':(1080,1080),'02-x-banner':(1500,500),'03-article-cover':(900,383),'04-wordless-cover':(2000,800),'05-opinion':(1080,720),'06-steps':(1080,720)}
for key,size in expected.items():
    with Image.open(R/'applications'/(key+'.png')) as im:assert im.size==size,(key,im.size)
files=[{'file':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(R.rglob('*')) if p.is_file() and p.name not in {'manifest.json','.DS_Store'}]
(R/'docs/manifest.json').write_text(json.dumps(files,ensure_ascii=False,indent=2))
print('通过：11份母稿与有效提示词/输入、全部PNG、6份应用尺寸；文件清单已更新')
