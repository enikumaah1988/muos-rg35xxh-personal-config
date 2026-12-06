import importlib.util,json,tempfile,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('f',Path(__file__).with_name('friendly-folders.py'));f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)

class FriendlyFolders(unittest.TestCase):
    def test_only_confirmed_existing_keys(self):
        raw=b'{"fc":"Nintendo Famicom","custom":"My label"}\n'
        self.assertEqual(f.mapping(f.updated(raw,b'{"fc":"FC"}',b'FC\n')),{"fc":"FC","custom":"My label"})
        with self.assertRaises(ValueError): f.updated(raw,b'{"fc":"FC"}',b'gb\n')
        with self.assertRaises(ValueError): f.updated(raw,b'{"gb":"GB"}',b'gb\n')
        with self.assertRaises(ValueError): f.updated(raw,b'{"fc":"FC","fc":"OTHER"}',b'fc\n')

    def test_plan_apply_restore(self):
        with tempfile.TemporaryDirectory() as temporary:
            p=Path(temporary)
            folder=p/'folder.json';overrides=p/'override.json';confirmed=p/'names.txt'
            raw=b'{"gb":"Nintendo Game Boy","other":"Untouched"}\r\n'
            folder.write_bytes(raw);overrides.write_text('{"gb":"GB"}');confirmed.write_text('gb\n')
            args=[str(folder),'--overrides',str(overrides),'--confirmed',str(confirmed)]
            f.main(['plan',*args])
            self.assertEqual(folder.read_bytes(),raw)
            with self.assertRaises(ValueError):f.main(['apply',*args,'--expect','stale'])
            f.main(['apply',*args,'--expect',f.digest(raw)])
            self.assertEqual(f.mapping(folder.read_bytes())['other'],'Untouched')
            with self.assertRaises(ValueError):f.main(['restore',str(folder),'--expect','stale'])
            f.main(['restore',str(folder),'--expect',f.digest(folder.read_bytes())])
            self.assertEqual(folder.read_bytes(),raw)

if __name__=='__main__':unittest.main()

