import csv
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from app import plan, apply, new_log


class RenameTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name).resolve()

    def tearDown(self):
        self.temp.cleanup()

    def test_numbering_matches_preview_and_log_across_two_batches(self):
        names = [f'{i}.JPG' for i in range(500, 0, -1)]
        for name in names:
            (self.folder / name).write_bytes(name.encode('ascii'))
        originals = sorted(names)
        sources = originals
        for prefix in ('photo_', 'item_'):
            targets = [f'{prefix}{i:04d}.jpg' for i in range(1, 501)]
            expected = list(zip(sources, targets))
            pairs = plan(self.folder, prefix, 1, '.jpg')
            self.assertEqual([(a.name, b.name) for a, b in pairs], expected)
            log = new_log(self.folder)
            self.assertEqual(apply(pairs, log), len(expected))
            with log.open(encoding='utf-8-sig', newline='') as stream:
                recorded = [(r['old'], r['new']) for r in csv.DictReader(stream)]
            self.assertEqual(recorded, expected)
            for original, target in zip(originals, targets):
                self.assertEqual((self.folder / target).read_bytes(), original.encode('ascii'))
            sources = targets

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
        (self.folder / 'PHOTO_0001.jpg').touch()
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
        self.assertEqual(log.read_text(), 'existing')

    def test_blank_folder(self):
        for folder in ('', '  '):
            with self.assertRaises(ValueError):
                plan(folder, 'new_')

    def test_repeat_runs(self):
        (self.folder / 'a.jpg').write_bytes(b'data')
        log1, log2 = new_log(self.folder), new_log(self.folder)
        self.assertEqual(apply(plan(self.folder, 'first_'), log1), 1)
        self.assertEqual(apply(plan(self.folder, 'second_'), log2), 1)
        self.assertTrue(log1.exists() and log2.exists())
        self.assertEqual((self.folder / 'second_0001.jpg').read_bytes(), b'data')

    def test_rollback(self):
        for name in ('a', 'b'):
            (self.folder / f'{name}.txt').write_text(name)
        pairs = plan(self.folder, 'new_')
        log = new_log(self.folder)
        original_link = os.link
        def fail_second(a, b):
            if b.name == 'new_0002.txt':
                raise OSError('simulated failure')
            return original_link(a, b)
        with patch('app.os.link', side_effect=fail_second), self.assertRaises(OSError):
            apply(pairs, log)
        self.assertEqual({p.name: p.read_text() for p in self.folder.iterdir()}, {'a.txt': 'a', 'b.txt': 'b'})

    def test_rollback_preserves_recreated_source(self):
        (self.folder / 'a.txt').write_text('original')
        (self.folder / 'b.txt').write_text('b')
        pairs = plan(self.folder, 'new_')
        log = new_log(self.folder)
        original_link = os.link
        def fail_second(a, b):
            if b.name == 'new_0002.txt':
                (self.folder / 'a.txt').write_text('external')
                raise OSError('simulated failure')
            return original_link(a, b)
        with patch('app.os.link', side_effect=fail_second), self.assertRaises(RuntimeError):
            apply(pairs, log)
        self.assertEqual((self.folder / 'a.txt').read_text(), 'external')
        self.assertEqual((self.folder / 'new_0001.txt').read_text(), 'original')
        self.assertTrue(log.exists())

    def test_new_collision_after_preview(self):
        (self.folder / 'a.txt').write_text('original')
        pairs = plan(self.folder, 'new_')
        (self.folder / 'NEW_0001.txt').write_text('external')
        with self.assertRaises(FileExistsError):
            apply(pairs, new_log(self.folder))
        self.assertEqual((self.folder / 'a.txt').read_text(), 'original')
        self.assertEqual((self.folder / 'NEW_0001.txt').read_text(), 'external')


if __name__ == '__main__':
    unittest.main()
