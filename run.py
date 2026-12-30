"""Bootstrap a private project or exercise the workflow with a local example."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import mkdtemp

from examples.check_profile import execute
from examples.profile import service

BASE = Path(__file__).resolve().parent
SKILL = BASE / 'skills/qa-cycle'
sys.path.insert(0, str(SKILL / 'scripts'))
import qa


def doctor(route):
    names = set()
    for source in (SKILL / 'references').glob('*.md'):
        names.update(re.findall(r'\$((?:codexqa-|ego-)[a-z-]+)', source.read_text(encoding='utf-8')))
    roots = [Path.home()/p/'skills' for p in ('.codex', '.agents')] + [Path.cwd()/'.agents/skills']
    for name in sorted(names):
        print(name, '已找到' if any((p/name/'SKILL.md').is_file() for p in roots) else '未找到')
    for program in ['codex', 'node', 'codexqa', 'ego-browser']:
        print(program, '可用' if shutil.which(program) else '未找到')
    if route:
        script = next((p/'codexqa-skill-router/scripts/suggest_route.py' for p in roots[:2]
                       if (p/'codexqa-skill-router/scripts/suggest_route.py').is_file()), None)
        if not script:
            raise SystemExit('没有找到已安装的路由脚本')
        subprocess.run([sys.executable, str(script), '--text', route], check=True)


def report(rows):
    cells = ['id', 'rule', 'sample', 'input', 'status', 'put', 'expected', 'actual', 'result']
    table = ''.join('<tr>' + ''.join('<td>' + escape(str(row[k])) + '</td>' for k in cells)
                    + '</tr>' for row in rows)
    return ('<!doctype html><html lang="zh"><meta charset="utf-8"><title>显示名 · 首测</title>'
            '<style>body{font:16px system-ui;margin:5%;color:#153453}table{border-collapse:collapse}'
            'td,th{border:1px solid #abc;padding:12px;white-space:pre}th{background:#edf6fa}</style>'
            '<h1>显示名保存与回查 · 首测</h1><p>本机模拟环境 · v1 · 虚构样本</p>'
            '<table><tr>' + ''.join('<th>'+s+'</th>' for s in
            '用例 依据 对象 输入 预期状态 实际状态 预期值 回查值 结论'.split()) +
            '</tr>' + table + '</table><p><a href="../evidence/v1.json">逐条回执</a></p></html>')


def demo(root):
    qa.initialize(root)
    folder = qa.new(root, 'PROFILE-1')

    def write(path, body):
        (folder/path).write_text(body + '\n', encoding='utf-8')

    write('requirement.md', '# 修改显示名\nR1 保存时去除首尾空格，重新打开显示去空格后的值。\n'
          'R2 全空白返回 422，并保留原值。')
    write('analysis.md', '# 人工分析示例\nPUT 调用 save，GET 重新读取。'
          'v1 校验用了 clean，但写入使用原值。R1 有风险，需实测确认。')
    shutil.copyfile(BASE/'examples/profile_cases.json', folder/'data/cases.json')
    shutil.copyfile(BASE/'examples/check_profile.py', folder/'automation/check_profile.py')
    cases = json.loads((folder/'data/cases.json').read_text(encoding='utf-8'))
    write('cases.md', '# 用例\n本机模拟用户按编号 PUT 修改资料，再 GET 回查。\n' +
          '\n'.join(f"- {c['id']} {c['rule']} {c['sample']} 输入 `{c['input']}`，"
                    f"预期 {c['status']}，回查 `{c['expected']}`" for c in cases))
    write('manual.md', '# Web 手测设计 · 未执行\n使用独立测试用户，打开资料编辑页。'
          '输入前后各两个空格的显示名，保存后重新进入，检查显示名及空格。')
    runs = []
    for version in ['v1', 'v2']:
        with service(fixed=version == 'v2') as port:
            rows = execute(port, cases)
        runs.append(rows)
        write('evidence/' + version + '.json', json.dumps(rows, ensure_ascii=False, indent=2))
        print(version, [(r['id'], r['result']) for r in rows])
        if version == 'v1':
            write('reports/first.html', report(rows))
            if [r['id'] for r in rows if r['result'] == '失败'] != ['C02']:
                raise RuntimeError('示例行为变化，停止生成复盘')
            write('defects.md', '# D1 显示名保留首尾空格\nC02 / U2 保存返回成功，'
                  '再次读取仍有空格，违反 R1。见 [首测回执](evidence/v1.json)。')
            write('STATUS.md', qa.CARD.format(key='PROFILE-1', env='local', round='v1', sample='U2',
                  state='待续测', day=date.today(), action='拿 v2 复测 C02 并检查 C01 和 C03',
                  proof='evidence/v1.json', note='[首测报告](reports/first.html) · D1 已复现'))
            qa.daily(root)
            shutil.copyfile(root/'BOARD.md', root/'FIRST-BOARD.md')
            qa.daily(root, ('PROFILE-1', qa.snapshot(qa.files(folder))))
        else:
            if not all(row['result'] == '通过' for row in rows):
                raise RuntimeError('复测有失败，保留原卡')
            write('feedback/D1.md', '# 保存成功但回查错误\n用原样本复测，保留 GET 断言。')
            write('STATUS.md', qa.CARD.format(key='PROFILE-1', env='local', round='v2', sample='U2',
                  state='已归档', day=date.today(), action='',
                  proof='evidence/v2.json', note='[原样本复测](evidence/v2.json) · 三条接口用例通过')
                  + 'v1 · U2 · [首测报告](reports/first.html) · [D1](defects.md)')
    for file, note in {
        'history': 'PROFILE-1 · local · v1 发现 D1，v2 复测通过。[回执](../requirements/PROFILE-1/evidence/v2.json)',
        'lessons': '保存成功但数据不符\nC02 不能只看 PUT。回查同一对象并保留空格做精确比较。',
        'paths': '修改显示名\n编辑 → 保存 → 重新读取同一份资料 → 与输入去掉首尾空格后的值对比。',
        'api': '资料读写\nPUT /profile/{sample} 后 GET 同一路径，核对 name。',
    }.items():
        with (root/'knowledge'/f'{file}.md').open('a', encoding='utf-8') as f:
            f.write('\n## ' + note + '\n')
    qa.daily(root)
    print('输出目录', root.resolve())
    return runs


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='mode')
    sub.add_parser('init').add_argument('directory', type=Path)
    sub.add_parser('doctor').add_argument('--route')
    sub.add_parser('demo')
    args = parser.parse_args()
    if args.mode == 'init':
        qa.initialize(args.directory)
        print(args.directory.resolve())
    elif args.mode == 'doctor':
        doctor(args.route)
    else:
        (BASE/'out').mkdir(exist_ok=True)
        demo(Path(mkdtemp(prefix='profile-', dir=BASE/'out')))
