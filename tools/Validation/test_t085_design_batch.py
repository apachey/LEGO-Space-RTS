#!/usr/bin/env python3
"""Negative contract and durable review tests; uses disposable synthetic receipts only."""
import copy
import importlib.util
import json
import re
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request,urlopen

import validate_t085_design_batch as validator

def workbench():
    spec=importlib.util.spec_from_file_location('t085_workbench',validator.ROOT/'tools/t085_review_workbench.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

class DesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.batch=validator.read(validator.PACKAGE/'registry.json');cls.workbench=workbench()
    def reject(self,mutate):
        d=copy.deepcopy(self.batch);mutate(d)
        with self.assertRaises(AssertionError):validator.validate(d,check_documents=False)
    def test_all31(self):self.assertEqual(31,validator.validate(self.batch)['canonicalObjects'])
    def test_missing_object(self):self.reject(lambda d:d['assets'].pop())
    def test_duplicate_object(self):self.reject(lambda d:d['assets'].__setitem__(1,d['assets'][0]))
    def test_changed_mask(self):self.reject(lambda d:d['assets'][0]['contentBuilding']['footprintMask'].__setitem__(0,'1'))
    def test_missing_state(self):self.reject(lambda d:d['assets'][0]['states'].pop('disabled'))
    def test_missing_socket(self):self.reject(lambda d:d['assets'][0]['sockets'].pop(0))
    def test_invented_binding(self):self.reject(lambda d:d['assets'][0]['eventBindings'][0].update(authority='NEW_SIMCORE_RULE'))
    def test_acceptance_fabrication(self):self.reject(lambda d:d['assets'][0]['acceptance'].update(directorAccepted=True))
    def test_production_authorization(self):self.reject(lambda d:d.update(productionAuthorized=True))
    def test_changed_reference(self):self.reject(lambda d:d['assets'][0]['visualReferences'][0].update(sha256='0'*64))
    def test_durable_journal_and_version_isolation(self):
        p=self.batch['assets'][0];base=dict(stableId=p['identity']['stableId'],designVersion=p['designVersion'],decision=None,comment='Тест: коментар 🧱')
        with tempfile.TemporaryDirectory() as temp:
            file=Path(temp)/'test-receipts.jsonl';j=self.workbench.Journal(file,self.batch)
            self.assertFalse(file.exists());self.assertEqual({},j.summary()['latest'])
            j.record(base);self.assertNotIn('decision',next(iter(j.summary()['latest'].values())))
            j.record(dict(base,decision='PROBLEM'));j.record(dict(base,decision='ACCEPT'));j.record(dict(base,comment='Новий коментар'))
            j2=self.workbench.Journal(file,self.batch);summary=j2.summary();self.assertEqual(4,summary['eventCount']);self.assertEqual('ACCEPT',next(iter(summary['latest'].values()))['decision'])
            self.assertEqual('Новий коментар',next(iter(summary['latest'].values()))['comment']);self.assertEqual('PROBLEM',j2.events()[1]['decision'])
            previous=file.read_bytes()
            for bad in [dict(base,designVersion='stale'),dict(base,stableId='building.fake'),dict(base,decision='AUTO_ACCEPT')]:
                with self.assertRaises(ValueError):j2.record(bad)
            self.assertEqual(previous,file.read_bytes())
    def test_corrupt_history_not_truncated(self):
        with tempfile.TemporaryDirectory() as temp:
            f=Path(temp)/'bad.jsonl';f.write_text('{broken');j=self.workbench.Journal(f,self.batch)
            with self.assertRaises(ValueError):j.events()
            self.assertEqual('{broken',f.read_text())
    def test_parallel_comment_writes_preserve_every_record(self):
        p=self.batch['assets'][0]
        with tempfile.TemporaryDirectory() as temp:
            j=self.workbench.Journal(Path(temp)/'parallel.jsonl',self.batch)
            def write(i):return j.record(dict(stableId=p['identity']['stableId'],designVersion=p['designVersion'],decision=None,comment='Тест '+str(i)))
            with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(write,range(24)))
            self.assertEqual(24,j.summary()['eventCount']);self.assertEqual(24,len({e['comment'] for e in j.events()}))
            self.assertNotIn('decision',next(iter(j.summary()['latest'].values())))
    def test_local_http_assets_and_write_guard(self):
        with tempfile.TemporaryDirectory() as temp:
            j=self.workbench.Journal(Path(temp)/'synthetic.jsonl',self.batch);server=self.workbench.make_server(self.batch,j)
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();url=f'http://127.0.0.1:{server.server_port}'
            try:
                with urlopen(url+'/') as r:
                    page=r.read().decode();self.assertIn('window.T085_TOKEN=',page)
                    token=json.loads(re.search(r'window.T085_TOKEN=("[^"]+")',page).group(1))
                with urlopen(url+'/api/batch') as r:self.assertEqual(31,len(json.load(r)['assets']))
                for p in self.batch['assets']:
                    for ref in p['visualReferences']:
                        with urlopen(url+'/asset/'+ref['file']) as r:
                            self.assertEqual(200,r.status);self.assertTrue(r.read())
                with self.assertRaises(HTTPError) as e:urlopen(Request(url+'/api/record',data=b'{}',headers={'Content-Type':'application/json'},method='POST'))
                self.assertEqual(403,e.exception.code);self.assertEqual({},j.summary()['latest'])
                p=self.batch['assets'][0];value=dict(stableId=p['identity']['stableId'],designVersion=p['designVersion'],decision=None,comment='Тимчасова HTTP-перевірка')
                request=Request(url+'/api/record',data=json.dumps(value).encode(),headers={'Content-Type':'application/json','X-T085-Token':token},method='POST')
                with urlopen(request) as r:self.assertEqual(1,json.load(r)['eventCount'])
                self.assertEqual('Тимчасова HTTP-перевірка',next(iter(self.workbench.Journal(j.path,self.batch).summary()['latest'].values()))['comment'])
                request=Request(url+'/api/record',data=json.dumps(value).encode(),headers={'Content-Type':'application/json','X-T085-Token':token,'Origin':'http://hostile.invalid'},method='POST')
                with self.assertRaises(HTTPError):urlopen(request)
                self.assertEqual(1,j.summary()['eventCount'])
                with self.assertRaises(HTTPError):urlopen(url+'/asset/SimCore/Runtime/Ecs/Components.cs')
                with self.assertRaises(HTTPError):urlopen(url+'/asset/../../etc/passwd')
            finally:server.shutdown();server.server_close();thread.join()

if __name__=='__main__':unittest.main()
