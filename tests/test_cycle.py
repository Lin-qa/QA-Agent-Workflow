from contextlib import redirect_stdout
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from run import demo, qa


class CycleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'team'
        qa.initialize(self.root)
        self.path = qa.new(self.root, 'R1')
        self.card = self.path / 'STATUS.md'
        self.proof = self.path / 'evidence/one.json'
        self.proof.write_text('{}', encoding='utf-8')
        self.card.write_text(qa.CARD.format(key='R1', env='local', round='v1', sample='A',
                             state='待续测', day='2025-01-01', action='读回 A',
                             proof='evidence/one.json', note='待核'), encoding='utf-8')

    def ack(self):
        return qa.daily(self.root, ('R1', qa.snapshot(qa.files(self.path))))

    def test_private_copy(self):
        self.assertTrue((self.root/'.agents/skills/qa-cycle/SKILL.md').is_file())
        subprocess.run([sys.executable, 'qa.py', 'new', 'R2'], cwd=self.root,
                       check=True, capture_output=True)
        self.assertTrue((self.root/'requirements/R2/STATUS.md').is_file())

    def test_reinitialization(self):
        with self.assertRaises(ValueError):
            qa.initialize(self.root)
        before = self.card.read_bytes()
        qa.new(self.root, 'R1')
        self.assertEqual(before, self.card.read_bytes())

    def test_no_path_escape(self):
        for key in ('../R2', '.hidden', '/root', 'R/3'):
            with self.assertRaises(ValueError):
                qa.new(self.root, key)

    def test_missing_card(self):
        self.card.unlink()
        self.assertIn('缺卡', qa.daily(self.root))
        qa.new(self.root, 'R1')
        self.assertIn('缺环境', qa.daily(self.root))
        self.assertTrue(self.proof.exists())

    def test_unverified_feedback_persists(self):
        self.ack()
        (self.path/'feedback/note.md').write_text('# 保存错误', encoding='utf-8')
        for _ in range(2):
            self.assertIn('feedback/note.md', qa.daily(self.root))
        self.assertIn('保存错误', (self.root/'INDEX.md').read_text(encoding='utf-8'))
        self.assertNotIn('feedback/note.md', self.ack())

    def test_missing_evidence(self):
        self.ack()
        self.proof.unlink()
        result = qa.daily(self.root)
        self.assertIn('移除', result)
        self.assertIn('链接失效', result)
        with self.assertRaises(ValueError):
            self.ack()

    def test_stale_confirmation(self):
        old = qa.snapshot(qa.files(self.path))
        self.proof.write_text('{"done": true}', encoding='utf-8')
        with self.assertRaises(ValueError):
            qa.daily(self.root, ('R1', old))

    def test_no_new_result(self):
        before = self.ack()
        board = self.root/'BOARD.md'
        stamp = board.stat().st_mtime_ns
        self.proof.touch()
        self.assertEqual(before, qa.daily(self.root))
        self.assertEqual(stamp, board.stat().st_mtime_ns)
        self.assertIn('2025-01-01', self.card.read_text(encoding='utf-8'))

    def test_wrong_object_or_date_format(self):
        self.card.write_text(self.card.read_text(encoding='utf-8').replace('R1', 'R2')
                             .replace('2025-01-01', '昨天'), encoding='utf-8')
        board = qa.daily(self.root)
        self.assertIn('需求编号不符', board)
        self.assertIn('日期格式错误', board)

    def test_shared_knowledge(self):
        group = qa.files(self.root/'knowledge')
        group['../PROJECT.md'] = qa.fingerprint(self.root/'PROJECT.md')
        self.assertNotIn('@knowledge', qa.daily(self.root, ('@knowledge', qa.snapshot(group))))
        (self.root/'knowledge/manual.md').write_text('# 重新登录', encoding='utf-8')
        self.assertIn('修改 [manual.md](knowledge/manual.md)', qa.daily(self.root))

    def test_real_http_roundtrip(self):
        target = self.root.parent/'demo'
        with redirect_stdout(io.StringIO()):
            first, second = demo(target)
        self.assertEqual([r['sample'] for r in first], [r['sample'] for r in second])
        self.assertEqual([r['result'] for r in first], ['通过', '失败', '通过'])
        self.assertTrue(all(r['result'] == '通过' for r in second))
        self.assertEqual(first[1]['put'], 200)
        self.assertNotEqual(first[1]['actual'], second[1]['actual'])
        board = (target/'BOARD.md').read_text(encoding='utf-8')
        self.assertIn('evidence/v2.json', board)
        self.assertNotIn('evidence/v1.json', board)
        self.assertIn('待续测', (target/'FIRST-BOARD.md').read_text(encoding='utf-8'))
