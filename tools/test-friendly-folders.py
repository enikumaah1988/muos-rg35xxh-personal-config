import importlib.util,json,tempfile,unittest,contextlib,io
from pathlib import Path
s=importlib.util.spec_from_file_location('tool',Path(__file__).with_name('friendly-folders.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class Safety(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name)/'offline';self.root.mkdir()
  self.raw=b'{"gb":"Nintendo Game Boy","gbc":"Nintendo Game Boy Color","keep":"unchanged"}\r\n'
  self.target=self.root/'folder.json';self.target.write_bytes(self.raw)
  self.backup=self.root/'folder.json.before-abbreviations'
  self.record=self.root/'folder.json.abbreviations-record.json'
  self.patch=self.root/'patch.json';self.patch.write_text('{"gb":"GB"}')
  (self.root/'confirmed.txt').write_text('gb\ngbc\n')
 def call(self,op,expect=None,target='folder.json'):
  args=[op,target,'--root',str(self.root),'--overrides','patch.json','--confirmed','confirmed.txt']
  if expect is not None:args+=['--expect',expect]
  with contextlib.redirect_stdout(io.StringIO()) as out:m.main(args)
  return out.getvalue()
 def apply(self):self.call('apply',m.digest(self.raw))
 def restore(self):self.call('restore',m.digest(self.target.read_bytes()))
 def test_plan_apply_restore(self):
  self.call('plan');self.assertEqual(self.target.read_bytes(),self.raw)
  self.assertFalse(self.record.exists());self.apply();self.assertEqual(m.mapping(self.target.read_bytes())['keep'],'unchanged')
  self.restore();self.assertEqual(self.target.read_bytes(),self.raw)
 def test_unconfirmed_or_missing(self):
  for data in ('{"other":"X"}','{"gb":"GB","gb":"X"}'):
   self.patch.write_text(data)
   with self.assertRaises(ValueError):self.call('plan')
 def test_existing_sidecars(self):
  for p in (self.backup,self.record):
   p.write_bytes(b'keep')
   with self.assertRaises(ValueError):self.apply()
   self.assertEqual(p.read_bytes(),b'keep');self.assertEqual(self.target.read_bytes(),self.raw);p.unlink()
 def test_modified_backup(self):
  self.apply();self.backup.write_bytes(b'{"gb":"other"}');current=self.target.read_bytes()
  with self.assertRaises(ValueError):self.restore()
  self.assertEqual(self.target.read_bytes(),current)
 def test_record_mismatch(self):
  self.apply();r=json.loads(self.record.read_text());r['target']='other/folder.json';self.record.write_text(json.dumps(r));current=self.target.read_bytes()
  with self.assertRaises(ValueError):self.restore()
  self.assertEqual(self.target.read_bytes(),current)
 def test_later_edit(self):
  self.apply();self.target.write_bytes(b'{"gb":"manual edit"}')
  with self.assertRaises(ValueError):self.restore()
  self.assertEqual(self.target.read_bytes(),b'{"gb":"manual edit"}')
 def test_outside(self):
  outside=self.root.parent/'folder.json';outside.write_bytes(self.raw)
  for target in ('../folder.json',str(outside)):
   with self.assertRaises(ValueError):self.call('plan',target=target)
 def test_link_and_junction_detection(self):
  from unittest.mock import patch
  alias=self.root/'alias'
  for method in ('is_symlink','is_junction'):
   with patch.object(type(alias),method,lambda p:p==alias):
    with self.assertRaises(ValueError):m.checked(alias/'folder.json')
 def test_duplicate_warning_and_rejection(self):
  self.patch.write_text('{"gb":"GB","gbc":"gb"}')
  self.assertIn('duplicate base label',self.call('plan'))
  with self.assertRaises(ValueError):self.apply()
  self.assertEqual(self.target.read_bytes(),self.raw)
 def test_stale_apply_hash(self):
  with self.assertRaises(ValueError):self.call('apply','stale')
  self.assertFalse(self.backup.exists())
if __name__=='__main__':unittest.main()

