import json,pathlib,shutil,sys,tempfile,unittest
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import verify_current_identity as identity
class CurrentIdentity(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.temp.name)
  files=['fixtures/current-synthetic-fixtures.json','manifests/registry-current-2026-12-29.json','manifests/cohorts/current-native-2026-12-29.json','consumers/current-native/Cargo.lock','consumers/current-js/package-lock.json']
  manifest=json.loads((ROOT/files[0]).read_text())
  for group in ['cbvault','plyresults']:files += [r['path'] for r in manifest[group]['files']]
  for s in files:
   p=self.root/s;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy(ROOT/s,p)
 def tearDown(self):self.temp.cleanup()
 def run_check(self):
  with patch.object(identity,'root',self.root):return identity.check()
 def test_clean_then_tampered_binary(self):
  self.assertEqual(len(self.run_check()['npm']),5)
  p=self.root/'fixtures/imported/cbvault/classic/fixture.cbh';p.write_bytes(p.read_bytes()+b'X')
  with self.assertRaises(AssertionError):self.run_check()
 def test_nested_duplicate_and_integrity(self):
  p=self.root/'consumers/current-js/package-lock.json';d=json.loads(p.read_text());r=d['packages']['node_modules/gigachess'];d['packages']['node_modules/gigaboard/node_modules/gigachess']=dict(r);p.write_text(json.dumps(d))
  with self.assertRaises(AssertionError):self.run_check()
  del d['packages']['node_modules/gigaboard/node_modules/gigachess'];r['integrity']='sha512-incorrect';p.write_text(json.dumps(d))
  with self.assertRaises(AssertionError):self.run_check()
