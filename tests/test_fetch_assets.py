import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


class FetchAssetsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.path = self.root / 'manifest.json'
        module_path = Path(__file__).resolve().parents[1] / 'tools/fetch_assets.py'
        spec = importlib.util.spec_from_file_location('fetch_assets', module_path)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.body = b'\xff\xd8fixture-not-for-evaluation'
        self.row = {'path': '.private/assets/x.jpg', 'url': 'https://www.chnmuseum.cn/example.jpg',
                    'sha256': hashlib.sha256(self.body).hexdigest(), 'asset_id': 'x'}

    def tearDown(self):
        self.temp.cleanup()

    def write(self, rows):
        self.path.write_text(json.dumps(rows))

    def test_pinned_bytes_are_written_and_cached_without_second_download(self):
        self.write([self.row])
        calls = []
        def fetch(url):
            calls.append(url)
            return self.body
        self.mod.materialize(self.path, self.root, fetch)
        self.mod.materialize(self.path, self.root, fetch)
        self.assertEqual(len(calls), 1)
        self.assertEqual((self.root / self.row['path']).read_bytes(), self.body)

    def test_changed_remote_bytes_are_not_written(self):
        self.write([self.row])
        with self.assertRaisesRegex(ValueError, 'hash'):
            self.mod.materialize(self.path, self.root, lambda _: b'changed')
        self.assertFalse((self.root / self.row['path']).exists())

    def test_unsafe_manifest_is_rejected_before_any_download(self):
        for update in ({'path': '../secret'}, {'url': 'file:///etc/passwd'},
                       {'url': 'https://localhost/x'}, {'sha256': 'not-a-hash'}):
            with self.subTest(update=update):
                self.write([self.row, {**self.row, **update, 'asset_id': 'bad'}])
                def never(_):
                    self.fail('download before complete manifest validation')
                with self.assertRaises(ValueError):
                    self.mod.materialize(self.path, self.root, never)

    def test_existing_changed_file_is_preserved_and_reported(self):
        target = self.root / self.row['path']
        target.parent.mkdir(parents=True)
        target.write_bytes(b'user-file')
        self.write([self.row])
        with self.assertRaisesRegex(ValueError, 'existing'):
            self.mod.materialize(self.path, self.root, lambda _: self.body)
        self.assertEqual(target.read_bytes(), b'user-file')


if __name__ == '__main__':
    unittest.main()
