import tempfile
import unittest
from pathlib import Path
from app import plan, apply

class RenameTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_preview_and_rename(self):
        (self.folder / 'x.jpg').write_bytes(b'123')
        (self.folder / 'y.txt').write_text('skip')
        pairs = plan(self.folder, 'photo_', 3, '.jpg')
        self.assertTrue((self.folder / 'x.jpg').exists())
        self.assertEqual(apply(pairs, self.folder / 'rename_log.csv'), 1)
        self.assertEqual((self.folder / 'photo_0003.jpg').read_bytes(), b'123')
        self.assertTrue((self.folder / 'y.txt').exists())

    def test_collision(self):
        (self.folder / 'a.jpg').touch()
        (self.folder / 'photo_0001.jpg').touch()
        with self.assertRaises(FileExistsError):
            plan(self.folder, 'photo_', 1, '.jpg')

    def test_bad_prefix(self):
        with self.assertRaises(ValueError):
            plan(self.folder, '../bad', 1)

    def test_existing_log(self):
        (self.folder / 'a.jpg').touch()
        log = self.folder / 'rename_log.csv'
        log.write_text('existing')
        with self.assertRaises(FileExistsError):
            apply(plan(self.folder, 'new_'), log)
        self.assertTrue((self.folder / 'a.jpg').exists())

if __name__ == '__main__':
    unittest.main()
