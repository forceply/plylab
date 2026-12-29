"""Adversarial scaffold checks; intentionally no production dependencies."""
import copy,importlib.util,json,pathlib,shutil,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from verify_manifest import validate
from verify_fixtures import validate as fixture_validate
from verify_cohort_lock import verify
from corpus import select
from inventory_public import classify

class Foundation(unittest.TestCase):
 def test_observation_never_admission(self):
    d=json.loads((ROOT/'manifests/registry-observed-2026-12-29.json').read_text());validate(d)
    for mutate in [lambda x:x.update(compatibility_claim=True),lambda x:x['packages'][0].update(sha256='x'),lambda x:x['packages'].append(x['packages'][0]),lambda x:x['packages'][0].update(archive_url='https://example.com/unverified')]:
      e=copy.deepcopy(d);mutate(e)
      with self.assertRaises(ValueError):validate(e)
 def test_fixture_tamper(self):
    fixture_validate()
    with tempfile.TemporaryDirectory() as d:
      root=pathlib.Path(d);shutil.copytree(ROOT/'fixtures',root/'fixtures');p=root/'fixtures/cases/shared-pgn-rich-001.pgn';p.write_bytes(p.read_bytes()+b'\n')
      with self.assertRaises(ValueError):fixture_validate(root)
 def test_registry_only_cohort_and_nominal_identity(self):
    m=ROOT/'manifests/cohorts/previous-plybyte-030-native-pgn-032.json';lock=ROOT/'consumers/previous-native/Cargo.lock';v=verify(m,lock);self.assertFalse(v['forceply_nominal_duplicates']);self.assertEqual(v['forceply_identities']['gigachess']['version'],'0.6.0')
    with tempfile.TemporaryDirectory() as d:
      p=pathlib.Path(d)/'Cargo.lock';s=lock.read_text();p.write_text(s.replace('registry+https://github.com/rust-lang/crates.io-index','git+https://example.com/fake',1))
      with self.assertRaises(ValueError):verify(m,p)
      p.write_text(s+'\n[[package]]\nname="gigachess"\nversion="0.6.1"\nsource="registry+https://github.com/rust-lang/crates.io-index"\nchecksum="dead"\n')
      with self.assertRaises(ValueError):verify(m,p)
 def test_inventory_exclusions(self):
    self.assertEqual(classify("crates/example/tests/data.pgn"),"candidate")
    self.assertIsNone(classify("room1/restricted/tests/data.pgn"))
    self.assertTrue(classify("benchmarks/competitive/results/10m.json").startswith("generated"))
    self.assertTrue(classify("vendor/example/tests/test.rs").startswith("third-party"))
 def test_large_corpus_plan(self):
    d=json.loads((ROOT/'fixtures/corpus-sources.json').read_text());s,t=select(d,'scale-10m');self.assertEqual(t['games'],10_000_000);self.assertGreaterEqual(s['source_games'],t['games']);self.assertIsNone(t['expected_sha256']);self.assertEqual(t['status'],'planned-large-capacity-only')
    with self.assertRaises(ValueError):select(d,'imaginary')
if __name__=='__main__':unittest.main()
