import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import release_check as rc
import repo_scan

ENTRY = '---\nname: wf-example\nmetadata:\n  version: "0.0.1"\n---\n[guide](references/a.md)'


class ReleaseCheckTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def git(self, *args):
        subprocess.run(['git', '-C', str(self.root), *args], capture_output=True, check=True)

    def fixture(self):
        self.git('init', '-q')
        self.git('remote', 'add', 'origin', 'git@github.com:example/wf-example.git')
        (self.root / 'SKILL.md').write_text(ENTRY, encoding='utf8')

    def test_offline_unborn_and_no_fetch(self):
        self.fixture()
        with patch.object(rc, 'github', side_effect=AssertionError):
            row = rc.inspect(self.root)
        self.assertEqual(row['local'], '0.0.1')
        self.assertEqual(row['repo'], 'example/wf-example')
        self.assertIsNone(row['head'])
        self.assertTrue(row['changes'])
        self.assertFalse((self.root / '.git/FETCH_HEAD').exists())

    def test_unavailable_is_not_current(self):
        self.fixture()
        with patch.object(rc, 'github', return_value={}):
            row = rc.inspect(self.root, True)
        self.assertEqual(row['github'], '信息不全')
        self.assertIsNone(row['release'])

    def test_copy_is_not_parent_repository(self):
        self.fixture()
        folder = self.root / 'copy'
        folder.mkdir()
        self.assertNotIn('head', rc.inspect(folder))

    def test_credentials_not_printed(self):
        self.fixture()
        url = 'https://dummy:placeholder@github.com/example/wf-example.git?x=hidden'
        self.git('remote', 'set-url', 'origin', url)
        self.assertIsNone(rc.github_name(url))
        self.assertEqual(repo_scan.describe(self.root)['remote'], 'https://github.com/example/wf-example.git')

    def package(self, extra):
        path = self.root / 'sample.zip'
        with zipfile.ZipFile(path, 'w') as z:
            z.writestr('wf-example/SKILL.md', ENTRY)
            for name in extra:
                z.writestr(name, 'demo')
        return path

    def test_zip_and_hash(self):
        path = self.package(['wf-example/references/a.md'])
        self.assertEqual(rc.verify_zip(path, 'wf-example', '0.0.1'), hashlib.sha256(path.read_bytes()).hexdigest())
        with self.assertRaises(ValueError):
            rc.verify_zip(path, 'wf-example', '0.0.2')

    def test_bad_packages(self):
        for name in ['wf-example/a.md', 'other/a.md', 'wf-example/../a','wf-example/outputs/a', 'wf-example/WORK/a']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                files = [] if name == 'wf-example/a.md' else ['wf-example/references/a.md']
                rc.verify_zip(self.package(files+[name]), 'wf-example', '0.0.1')

    def test_visibility_is_explicit(self):
        result = subprocess.run([sys.executable, str(ROOT/'scripts/gh_api.py'), '--dry-run', 'create-repo', '--name', 'example'], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'--private', result.stderr)
        self.assertIn(b'--public', result.stderr)
