import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_exe  # noqa: E402


class BuildSourceTests(unittest.TestCase):
    """S3-3.3/3.4：构建只认仓库，版本号单一来源。

    旧网页工作副本（D:/Ai-Files/Tools/Html/settlement-tool）已于 2026-12-15 删除，
    两边比对与 WORK_COPY 常量一并去掉，用例只保留仓库侧校验。
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'repo'
        (self.root / 'assets').mkdir(parents=True, exist_ok=True)
        (self.root / 'settlement-workbench.html').write_text('<html>页面</html>', encoding='utf-8')
        (self.root / 'VERSION').write_text('2.8.4\n', encoding='utf-8')
        self.original = build_exe.WEB_ROOT
        build_exe.WEB_ROOT = str(self.root)

    def tearDown(self):
        build_exe.WEB_ROOT = self.original

    def test_default_source_is_repo(self):
        source = (ROOT / 'tools' / 'build_exe.py').read_text(encoding='utf-8')
        self.assertNotIn('Tools\\Html', source.split('WEB_ROOT = ')[1].split('\n')[0])

    def test_work_copy_removed(self):
        self.assertFalse(hasattr(build_exe, 'WORK_COPY'))

    def test_same_page_passes(self):
        self.assertIsNone(build_exe.check_sources())

    def test_missing_page_aborts(self):
        (self.root / 'settlement-workbench.html').unlink()
        problem = build_exe.check_sources()
        self.assertIsNotNone(problem)
        self.assertIn('找不到页面文件', problem)

    def test_page_has_no_hardcoded_version(self):
        page = (ROOT / 'settlement-workbench.html').read_text(encoding='utf-8')
        self.assertIn('window.SETTLEMENT_VERSION', page)
        self.assertNotIn("const APP_VERSION = '2.8.3'", page)
        self.assertIn('assets/version.js', page)

    def test_version_file_matches_js(self):
        version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
        js = (ROOT / 'assets' / 'version.js').read_text(encoding='utf-8')
        self.assertIn("window.SETTLEMENT_VERSION = '%s'" % version, js)

    def test_npm_units_manifest_matches_files(self):
        import json
        manifest = json.loads((ROOT / 'tests' / 'suites.json').read_text(encoding='utf-8'))
        for suite in manifest['unit'] + manifest['ui']:
            self.assertTrue((ROOT / 'tests' / suite['file']).is_file(), '清单里缺文件：%s' % suite['file'])


if __name__ == '__main__':
    unittest.main()