"""本地视觉档案。仅保存明确确认的版本，不修改参考图。"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile


STORE = Path.home() / '.wild-designer'
FIELDS = {'style', 'colors', 'type', 'identity', 'layout', 'avoid', 'usage', 'image'}


IMAGES = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.avif'}
WORK_FILES = IMAGES | {'.html', '.htm', '.css', '.svg', '.pdf'}


def validate_works(works):
    if not isinstance(works, dict):
        raise ValueError('作品索引格式错误')
    for name, files in works.items():
        if not name.strip() or not isinstance(files, list) or not files:
            raise ValueError('作品名或文件列表无效')
        for item in files:
            if (not isinstance(item, dict) or set(item) != {'path', 'digest'}
                    or not isinstance(item['path'], str) or not isinstance(item['digest'], str)
                    or not re.fullmatch('[a-f0-9]{64}', item['digest'])):
                raise ValueError('作品文件记录无效')


def folder(project):
    if project is None:
        return STORE / 'personal'
    root = Path(project).resolve(strict=True)
    if not root.is_dir() or root == Path.home().resolve() or root == root.parent:
        raise ValueError('请指定创作项目根目录')
    key = hashlib.sha256(str(root).encode()).hexdigest()
    return STORE / ('project-' + key)


def snapshot(base, version=None):
    if STORE.is_symlink() or base.is_symlink():
        raise ValueError('档案目录不能是符号链接')
    if version is None:
        if not base.exists():
            return 0, {}
        version = max((int(p.stem) for p in base.iterdir()
                       if p.suffix == '.json' and p.stem.isdecimal()), default=0)
        if not version:
            return 0, {}
    path = base / f'{version}.json'
    if path.is_symlink() or not path.is_file():
        raise ValueError('找不到可用的档案版本')
    data = json.loads(path.read_text(encoding='utf8'))
    if not isinstance(data, dict) or not data:
        raise ValueError('档案格式错误')
    for name, card in data.items():
        if not name.strip() or not isinstance(card, dict) or not card.get('style'):
            raise ValueError('档案缺少品牌或风格')
        validate_works(card.get('works', {}))
        if card.keys() - FIELDS - {'digest', 'works'} or not all(
                isinstance(v, str) and v.strip() for k, v in card.items() if k != 'works'):
            raise ValueError('档案字段错误')
        if ('image' in card) != ('digest' in card):
            raise ValueError('参考图记录不完整')
    return version, data


def fingerprint(image, allowed=IMAGES):
    path = Path(image)
    if not path.is_absolute() or path.suffix.lower() not in allowed:
        raise ValueError('请提供支持格式的已授权本地文件绝对路径')
    if path.resolve() != path or not path.is_file():
        raise ValueError('文件不可用或路径含链接')
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            digest.update(chunk)
    return digest.hexdigest()


def lookup(project, brand, personal, version, work=None):
    scope = 'project' if project else 'personal'
    number, cards = snapshot(folder(project), version)
    # 项目有记录时即使品牌不匹配，也不能悄悄切换到个人档案。
    if not cards and project and personal and version is None:
        scope = 'personal'
        number, cards = snapshot(folder(None))
    result = {'scope': scope, 'version': number}
    if not brand and len(cards) > 1:
        return dict(result, status='choose', brands=sorted(cards))
    if not brand and cards:
        brand = next(iter(cards))
    if brand not in cards:
        return dict(result, status='missing')
    card = cards[brand].copy()
    works = card.pop('works', {})
    if works:
        result['works'] = sorted(works)
    if work:
        result.update(brand=brand, work=work)
        if work not in works:
            return dict(result, status='work_missing')
        # 整组核验，出现异常时只报告序号，不交付不完整的套图。
        files = works[work]
        for index, item in enumerate(files, 1):
            try:
                if fingerprint(item['path'], WORK_FILES) != item['digest']:
                    return dict(result, status='file_changed', index=index)
            except (ValueError, OSError, RuntimeError):
                return dict(result, status='file_missing', index=index)
        return dict(result, status='work_ready', files=[f['path'] for f in files])
    status = 'ready'
    if 'image' in card:
        expected = card.pop('digest')
        try:
            if fingerprint(card['image']) != expected:
                status = 'image_changed'
        except (ValueError, OSError):
            status = 'image_missing'
        if status != 'ready':
            del card['image']
    return dict(result, status=status, brand=brand, card=card)


def update_work(card, name, paths):
    works = card.setdefault('works', {})
    if paths is None:
        if name not in works:
            raise ValueError('没有该作品关联')
        del works[name]
        if not works:
            del card['works']
        return
    if not isinstance(paths, list) or not paths or not all(isinstance(p, str) for p in paths):
        raise ValueError('请按顺序提供非空文件路径列表，解除关联用 null')
    works[name] = [{'path': p, 'digest': fingerprint(p, WORK_FILES)} for p in paths]


def save(project, brand, expected, patch, work=None):
    allowed = FIELDS | {'files'} if work else FIELDS
    if not brand or not isinstance(patch, dict) or not patch or patch.keys() - allowed:
        raise ValueError('需要品牌名和有效的长期偏好字段')
    base = folder(project)
    number, cards = snapshot(base)
    if expected != number:
        raise ValueError('档案版本已变化，请重新读取后核对')
    card = cards.setdefault(brand, {})
    if work:
        if 'files' not in patch:
            raise ValueError('关联作品必须指定 files')
        update_work(card, work, patch.pop('files'))
    for key, value in patch.items():
        if value is None:
            card.pop(key, None)
        elif isinstance(value, str) and value.strip():
            card[key] = value.strip()
        else:
            raise ValueError('字段须为非空文本或 null')
    if not card.get('style'):
        raise ValueError('首次保存需要明确风格')
    if 'image' in patch:
        card.pop('digest', None)
        if 'image' in card:
            card['digest'] = fingerprint(card['image'])
    for directory in (STORE, base):
        directory.mkdir(mode=0o700, exist_ok=True)
    target = base / f'{number + 1}.json'
    # 写完再创建正式名称。并发保存只能有一方成功，旧版始终不变。
    with tempfile.NamedTemporaryFile(dir=base, delete=False) as temp:
        source = Path(temp.name)
    try:
        source.write_text(json.dumps(cards, ensure_ascii=False, indent=2), encoding='utf8')
        target.hardlink_to(source)
    finally:
        source.unlink(missing_ok=True)
    if snapshot(base, number + 1)[1] != cards:
        raise ValueError('档案回读不一致')
    return {'status': 'saved', 'brand': brand, 'version': number + 1, 'path': str(target)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['load', 'save'])
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument('--project')
    scope.add_argument('--personal', action='store_true')
    parser.add_argument('--allow-personal', action='store_true')
    parser.add_argument('--brand', type=str.strip)
    parser.add_argument('--work', type=str.strip, help='按名称核验或更新一组已确认的作品文件')
    parser.add_argument('--version', type=int)
    parser.add_argument('--confirmed', action='store_true')
    args = parser.parse_args()
    if args.project == '' or args.brand == '':
        parser.error('项目或品牌不能为空')
    if args.work is not None and (not args.work or not args.brand or args.allow_personal):
        parser.error('作品需要明确的名称、品牌和唯一范围')
    if args.action == 'load':
        return lookup(args.project, args.brand, args.allow_personal, args.version, args.work)
    if not args.confirmed or args.version is None or args.allow_personal:
        parser.error('保存需要明确授权、当前版本和唯一范围')
    return save(args.project, args.brand, args.version, json.load(sys.stdin), args.work)


if __name__ == '__main__':
    try:
        print(json.dumps(main(), ensure_ascii=False))
    except (OSError, ValueError) as error:
        sys.exit(f'无法完成档案操作：{error}')
