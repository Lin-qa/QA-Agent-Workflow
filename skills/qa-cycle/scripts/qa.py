"""Local QA notebook. Python 3.10+. No network or model calls."""
import argparse
import hashlib
import json
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote, unquote

SKILL = Path(__file__).resolve().parents[1]
STATES = {'待开测', '进行中', '待续测', '暂停补测', '已归档', '历史参考'}
NOTES = {
    'PROJECT.md': '项目基线\n\n系统与仓库、版本核对方法、环境、角色与授权范围、凭据领取方式、资源隔离和恢复、发布条件。',
    'knowledge/paths.md': '业务地图\n\n动作 → 入口 → 角色 → 前置配置 → 样本 → 结果查询位置 → 最近验证证据。',
    'knowledge/api.md': '接口索引\n\n业务动作、方法与路径、关键入参、业务码、回查字段、异步时限、证据。',
    'knowledge/resources.md': '资源台账\n\n环境、用途、角色代号、占用、清理状态、最近实测日期、原始证据。',
    'knowledge/history.md': '测试总结\n\n按需求和轮次记录环境、版本、样本、结果、未验证项、资源收尾及报告链接。',
    'knowledge/lessons.md': '按现象查复盘\n\n现象 → 原用例 → 判定依据 → 纠正动作 → 复核证据 → 下次必查。',
    'knowledge/manual.md': '实测手册\n\n记录已验证的操作步骤、适用条件、反例、清理方式和证据链接。',
}
FIELDS = ['环境', '轮次', '对象', '接续状态', '核对日期', '下一步', '证据']
CARD = """---
需求编号: {key}
环境: {env}
轮次: {round}
对象: {sample}
接续状态: {state}
核对日期: {day}
下一步: {action}
证据: {proof}
---

## 本轮接续

{note}

## 历史轮次
"""


def create(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with path.open('x', encoding='utf-8') as f:
            f.write(body)


def initialize(root):
    root = root.resolve()
    if root.exists() and any(root.iterdir()):
        raise ValueError('请选择空的私有工作目录，已有项目用 new 或 daily')
    root.mkdir(parents=True, exist_ok=True)
    target = root / '.agents/skills/qa-cycle'
    shutil.copytree(SKILL, target, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    create(root / 'qa.py', "from runpy import run_path\nfrom pathlib import Path\n"
           "run_path(str(Path(__file__).parent / '.agents/skills/qa-cycle/scripts/qa.py'), run_name='__main__')\n")
    create(root / '.gitignore', '*\n')
    (root / 'requirements').mkdir()
    for path, body in NOTES.items():
        create(root / path, '# ' + body + '\n')
    shutil.copyfile(SKILL / 'assets/board.base', root / '需求接班.base')
    create(root / 'AGENTS.md', (SKILL / 'assets/project.md').read_text(encoding='utf-8'))
    daily(root)


def valid_key(key):
    if not re.fullmatch(r'[\w][\w.-]{0,99}', key):
        raise ValueError('需求编号仅支持字母、数字、汉字、下划线、点和短横线')
    return key


def check(root):
    if (root / 'PROJECT.md').is_symlink() or not (root / 'PROJECT.md').is_file() or not (root / 'requirements').is_dir():
        raise ValueError('请先 init 并切换到相应的 QA 目录')
    for folder in ['requirements', 'knowledge', '.qa']:
        base = root / folder
        if base.is_symlink() or any(p.is_symlink() for p in base.rglob('*')):
            raise ValueError(f'{folder} 中有符号链接，请核对资料范围')


def new(root, key):
    check(root)
    path = root / 'requirements' / valid_key(key)
    for folder in ['evidence', 'reports', 'feedback', 'data', 'automation']:
        (path / folder).mkdir(parents=True, exist_ok=True)
    for name, label in [('requirement', '原始需求与验收依据'), ('analysis', '验收点、代码影响与待确认问题'),
                        ('cases', '编号 / 依据 / 角色 / 样本 / 前提 / 步骤 / 预期 / 结果 / 证据'),
                        ('manual', '主流程手测步骤与结果回填'), ('defects', '已复现缺陷与修复复测')]:
        create(path / (name + '.md'), '# ' + label + '\n')
    create(path / 'STATUS.md', CARD.format(key=key, env='', round='', sample='', state='待开测',
           day='', action='核实环境、版本和首个样本', proof='', note='尚未执行'))
    return path


def fingerprint(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 256), b''):
            h.update(chunk)
    return h.hexdigest()


def files(folder):
    return {p.relative_to(folder).as_posix(): fingerprint(p) for p in sorted(folder.rglob('*'))
            if p.is_file() and not any(part.startswith('.') or part == '__pycache__'
                                      for part in p.relative_to(folder).parts)}


def read_card(folder):
    path = folder / 'STATUS.md'
    if not path.exists():
        return {}, ['缺卡，核对材料后运行 new 补卡']
    raw = path.read_text(encoding='utf-8')
    parts = raw.split('---\n', 2)
    if len(parts) != 3 or parts[0]:
        return {}, ['卡头格式错误']
    card = {}
    for line in parts[1].splitlines():
        key, _, value = line.partition(':')
        card[key.strip()] = value.strip()
    issues = []
    if card.get('需求编号') != folder.name:
        issues.append('需求编号不符')
    if card.get('接续状态') not in STATES:
        issues.append('状态无效')
    for field in FIELDS:
        if field == '下一步' and card.get('接续状态') in ('已归档', '历史参考'):
            continue
        if not card.get(field):
            issues.append('缺' + field)
    if card.get('核对日期'):
        try:
            date.fromisoformat(card['核对日期'])
        except ValueError:
            issues.append('日期格式错误')
    links = re.findall(r'\]\(([^)]+)\)', parts[2])
    if card.get('证据'):
        links.append(card['证据'])
    for link in links:
        dest = (folder / unquote(link.split('#')[0])).resolve()
        if not dest.is_relative_to(folder.resolve()) or not dest.is_file() or not dest.stat().st_size:
            issues.append('链接失效或超出需求目录 ' + link)
    return card, issues


def update(path, body):
    if path.is_symlink():
        raise ValueError('生成文件不能是符号链接')
    if path.exists() and path.read_text(encoding='utf-8') == body:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(body, encoding='utf-8')
    temp.replace(path)


def snapshot(current):
    return hashlib.sha256(json.dumps(current, sort_keys=True).encode()).hexdigest()[:16]


def daily(root, approve=None):
    check(root)
    db = root / '.qa/reviewed.json'
    old = json.loads(db.read_text(encoding='utf-8')) if db.exists() else {}
    folders = {p.name: p for p in sorted((root / 'requirements').iterdir())
               if p.is_dir() and not p.name.startswith('.')}
    rows, pending, index = [], [], ['# 本地知识索引', '']
    seen = False
    for key in sorted(set(folders) | set(old) | {'@knowledge'}):
        shared = key == '@knowledge'
        path = root / 'knowledge' if shared else folders.get(key)
        if path is None:
            pending.append(f'- {key} 目录缺失，请查归档记录')
            continue
        current = files(path)
        if shared:
            current['../PROJECT.md'] = fingerprint(root / 'PROJECT.md')
        before = old.get(key, {})
        changed = sorted(p for p in set(before) | set(current) if current.get(p) != before.get(p))
        token = snapshot(current)
        card, issues = ({}, []) if shared else read_card(path)
        if approve and approve[0] == key:
            if issues or token != approve[1]:
                raise ValueError('卡片有缺项或内容已变化，请重新 daily 并核对')
            old[key] = current
            changed = []
            seen = True
        prefix = 'knowledge/' if shared else 'requirements/' + key + '/'
        if not shared:
            link = quote(prefix + ('STATUS.md' if card else ''))
            rows.append(f'- [{key}]({link}) · ' + ' · '.join(card.get(k) or ('—' if k == '下一步' and not issues else '待核') for k in FIELDS[:-1]))
        if issues or changed:
            pending.append(f'### {key}  `{token}`')
            pending.extend('- ' + problem for problem in issues)
            for p in changed:
                action = '移除' if p not in current else '新增' if p not in before else '修改'
                pending.append(f'- {action} ' + (f'[{p}]({quote(prefix + p)})' if p in current else p))
        for name in current:
            if name.endswith('.md'):
                titles = [s.lstrip('# ') for s in (path/name).read_text(encoding='utf-8').splitlines()
                          if s.startswith('# ') or s.startswith('## ')]
                index.append(f'- [{key} / {name}]({quote(prefix + name)}) ' + ' · '.join(titles))
    if approve and not seen:
        raise ValueError('未找到待核对象')
    board = ['# 需求接班', '', '## 待补交接', ''] + (pending or ['暂无']) + ['', '## 全部需求', ''] + rows
    update(root / 'BOARD.md', '\n'.join(board) + '\n')
    update(root / 'INDEX.md', '\n'.join(index) + '\n')
    if approve:
        update(db, json.dumps(old, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    return '\n'.join(board)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='mode', required=True)
    sub.add_parser('init').add_argument('directory', type=Path)
    sub.add_parser('new').add_argument('key')
    sub.add_parser('daily')
    ack = sub.add_parser('reviewed')
    ack.add_argument('key')
    ack.add_argument('snapshot')
    args = parser.parse_args()
    root = Path.cwd()
    if args.mode == 'init':
        initialize(args.directory)
        print(args.directory.resolve())
    elif args.mode == 'new':
        print(new(root, args.key))
    else:
        print(daily(root, (args.key, args.snapshot) if args.mode == 'reviewed' else None))


if __name__ == '__main__':
    main()
