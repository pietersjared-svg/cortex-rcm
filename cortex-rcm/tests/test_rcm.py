import tempfile
import unittest
from pathlib import Path
from cortex_rcm.core import build, verify, plan, RCMError
from cortex_rcm.__main__ import main

class ContextTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/'source'; self.root.mkdir()
        (self.root/'a.md').write_text('alpha',encoding='utf-8')
        (self.root/'b.txt').write_text('beta',encoding='utf-8')
    def test_determinism(self):
        a=build(self.root,['a.md','b.txt']); self.assertEqual(a,build(self.root,['a.md','b.txt'])); self.assertTrue(verify(self.root,*a))
    def test_source_change(self):
        a=build(self.root,['a.md']); (self.root/'a.md').write_text('change',encoding='utf-8'); self.assertFalse(verify(self.root,*a))
    def test_bundle_tamper(self):
        b,m=build(self.root,['a.md']); self.assertFalse(verify(self.root,b+b'x',m))
    def test_manifest_tamper(self):
        b,m=build(self.root,['a.md']); m['bundle_bytes']+=1; self.assertFalse(verify(self.root,b,m))
    def test_budget(self):
        b,m=build(self.root,['a.md','b.txt'],budget=1); self.assertEqual(b,b''); self.assertEqual([f['status'] for f in m['files']],['omitted_budget']*2)
    def test_priority(self):
        first,_=build(self.root,['a.md']); b,m=build(self.root,['a.md','b.txt'],budget=len(first)); self.assertEqual(b,first); self.assertEqual(m['files'][1]['status'],'omitted_budget')
    def test_traversal(self):
        for p in ['../a.md','/a.md','x/../a.md','C:/a.md','x\\a.md']:
            with self.subTest(p=p), self.assertRaises(RCMError): build(self.root,[p])
    def test_secret_path(self):
        (self.root/'credentials.md').write_text('sample',encoding='utf-8')
        with self.assertRaises(RCMError): build(self.root,['credentials.md'])
    def test_secret_content(self):
        (self.root/'a.md').write_text('api_key = '+'a'*20,encoding='utf-8')
        with self.assertRaises(RCMError): build(self.root,['a.md'])
    def test_file_limit(self):
        with self.assertRaises(RCMError): build(self.root,['a.md'],max_file=1)
    def test_duplicate(self):
        with self.assertRaises(RCMError): build(self.root,['a.md','a.md'])
    def test_invalid_utf8(self):
        (self.root/'a.md').write_bytes(b'\xff')
        with self.assertRaises(RCMError): build(self.root,['a.md'])
    def test_symlink(self):
        try: (self.root/'link.md').symlink_to(self.root/'a.md')
        except OSError: self.skipTest('Symlinks unavailable')
        with self.assertRaises(RCMError): build(self.root,['link.md'])
    def test_cli_roundtrip(self):
        import contextlib, io
        f=self.root.parent/'files.json'; f.write_text('["a.md"]',encoding='utf-8'); out=self.root.parent/'out'
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            args=['--root',str(self.root),'--out',str(out)]
            self.assertEqual(main(['build',*args,'--files',str(f)]),0)
            self.assertEqual(main(['verify',*args]),0)
            self.assertEqual(main(['build',*args,'--files',str(f)]),2)
            self.assertEqual(main(['build','--root',str(self.root),'--out',str(self.root/'inside'),'--files',str(f)]),2)

class PlanTests(unittest.TestCase):
    def test_plan(self):
        r=plan(100,20,[{'id':'a','memory_mib':70},{'id':'b','memory_mib':30,'priority':1}]); self.assertEqual([j['status'] for j in r['jobs']],['admit','defer']); self.assertEqual(r['remaining_mib'],50)
    def test_zero_capacity(self): self.assertEqual(plan(0,0,[{'id':'a','memory_mib':1}])['jobs'][0]['status'],'defer')
    def test_bad_reserve(self):
        with self.assertRaises(RCMError): plan(10,11,[])
    def test_bad_job(self):
        with self.assertRaises(RCMError): plan(10,0,[{'id':'a','memory_mib':-1}])
    def test_duplicate(self):
        with self.assertRaises(RCMError): plan(10,0,[{'id':'a','memory_mib':1}]*2)

if __name__=='__main__': unittest.main()
