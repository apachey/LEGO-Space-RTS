"""Run the supplied .command under macOS Bash3.2; never opens a real window."""
import unittest,tempfile,subprocess,os,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'Builds/macOS/Review T085-T086 Three Rebuilt Buildings.command'
class LauncherTests(unittest.TestCase):
 def invoke(self,args=(),failure='0'):
  with tempfile.TemporaryDirectory(prefix='t086-launcher-',dir='/private/tmp') as tmp:
   root=Path(tmp);script=root/'Builds/macOS'/SOURCE.name;script.parent.mkdir(parents=True);shutil.copy2(SOURCE,script)
   artifacts=root/'Artifacts/T086-Methodology-Rework-2026-10-13';artifacts.mkdir(parents=True)
   trace=root/'trace.jsonl';engine=root/'Pinned Godot stub';engine.write_text('''#!/usr/bin/env python3
import sys,os,json
with open(os.environ['T086_TEST_TRACE'],'a') as f:f.write(json.dumps(sys.argv[1:])+'\\n')
if sys.argv[1:]==['--version']:print('4.7.1.stable.mono.official.fixture');raise SystemExit(0)
if '--import' in sys.argv:raise SystemExit(int(os.environ['T086_TEST_IMPORT_EXIT']))
raise SystemExit(0)
''');engine.chmod(0o755)
   env=dict(os.environ,GODOT_BIN=str(engine),T086_TEST_TRACE=str(trace),T086_TEST_IMPORT_EXIT=failure)
   result=subprocess.run(['/bin/bash',str(script),*args],env=env,text=True,capture_output=True)
   calls=[json.loads(s) for s in trace.read_text().splitlines()]
   return result,calls
 def test_normal_zero_argument_launch_reaches_runtime(self):
  r,c=self.invoke();self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(len(c),3)
  self.assertIn('--import',c[1]);self.assertIn('--headless',c[1]);self.assertIn('--path',c[2]);self.assertNotIn('--headless',c[2]);self.assertIn('--artifacts',c[2])
 def test_capture_argument_forwarded_to_runtime(self):
  r,c=self.invoke(['--capture-one']);self.assertEqual(r.returncode,0,r.stderr);self.assertIn('--capture-one',c[-1]);self.assertNotIn('--headless',c[-1])
 def test_audit_launch_is_headless(self):
  r,c=self.invoke(['--audit']);self.assertEqual(r.returncode,0,r.stderr);self.assertIn('--audit',c[-1]);self.assertIn('--headless',c[-1])
 def test_failed_import_prevents_runtime_and_preserves_exit_code(self):
  r,c=self.invoke(failure='37');self.assertEqual(r.returncode,37);self.assertEqual(len(c),2)
if __name__=='__main__':unittest.main()
