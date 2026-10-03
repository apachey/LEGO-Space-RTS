#!/usr/bin/env python3
"""BLOCKING_NOW: UX persistence/coverage regression, using disposable data only."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
REAL = ROOT / "Artifacts/T084-Reconciliation/workbench"
sys.path.insert(0, str(ROOT / "tools"))
import t084_review_workbench as workbench


class WorkbenchUX(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="t084-ux-")
        cls.folder = Path(cls.temp.name)
        for name in ("review-data.json", "queue-reduction.json", "isolation-map.json", "review-overrides.v1.json"):
            shutil.copyfile(REAL / name, cls.folder / name)
        # The live queue advances after human review. Exercise the unchanged
        # 57-question input contract against its frozen pre-resolution queue.
        fixture = REAL / 'automated-resolution/before-queue-reduction.json'
        if fixture.exists():
            shutil.copyfile(fixture, cls.folder / 'queue-reduction.json')
        cls.original_overrides = (REAL / "review-overrides.v1.json").read_bytes()
        cls.original_data = json.loads(cls.original_overrides)
        cls.data = workbench.read(cls.folder / "review-data.json")
        cls.reduction = workbench.read(cls.folder / "queue-reduction.json")
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            cls.port = s.getsockname()[1]
        cls.url = f"http://127.0.0.1:{cls.port}"
        cls.env = {**os.environ, "T084_REVIEW_PORT": str(cls.port),
                   "T084_REVIEW_ROOT": str(ROOT), "T084_REVIEW_DATA_DIR": str(cls.folder)}
        cls.start_server()

    @classmethod
    def start_server(cls):
        cls.server = subprocess.Popen(["node", str(ROOT / "tools/t084_review_ui/server.mjs")],
                                      env=cls.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        for _ in range(100):
            if cls.server.poll() is not None:
                raise RuntimeError(cls.server.stdout.read().decode())
            try:
                urllib.request.urlopen(cls.url + "/api/data", timeout=.2).close()
                return
            except OSError:
                time.sleep(.03)
        raise RuntimeError("test server did not start")

    @classmethod
    def stop_server(cls):
        cls.server.terminate()
        cls.server.wait(timeout=5)
        cls.server.stdout.close()

    @classmethod
    def tearDownClass(cls):
        cls.stop_server()
        assert (REAL / "review-overrides.v1.json").read_bytes() == cls.original_overrides
        cls.temp.cleanup()

    def request(self, route, body=None, origin=None):
        if body is not None and route == '/api/override' and 'expected_decisions' not in body:
            body = dict(body)
            record = json.loads((self.folder / 'review-overrides.v1.json').read_text())
            kind, rid = body.get('kind'), body.get('id')
            row = next((g for g in self.reduction['part_groups'] if g['id'] == rid), {}) if kind == 'part_group' else {}
            ids = row.get('case_ids', [rid])
            bucket = 'assembly_decisions' if kind == 'assembly' else 'part_decisions'
            body['expected_decisions'] = {i: record[bucket].get(i) for i in ids}
            body['expected_comment'] = record.get('review_comments', {}).get(str(kind) + ':' + str(rid))
        headers = {"Origin": origin or self.url, "Content-Type": "application/json"}
        req = urllib.request.Request(self.url + route, data=json.dumps(body).encode() if body is not None else None,
                                     headers=headers)
        with urllib.request.urlopen(req, timeout=20) as response:
            return response.read()

    def reset_overrides(self):
        (self.folder / "review-overrides.v1.json").write_bytes(self.original_overrides)

    def comment_body(self, kind, row, text, record=None):
        record = record or json.loads(self.request('/api/overrides'))
        bucket = 'assembly_decisions' if kind == 'assembly' else 'part_decisions'
        ids = row.get('case_ids', [row['id']])
        return {'kind': kind, 'id': row['id'], 'text': text,
                'expected_comment': record.get('review_comments', {}).get(kind + ':' + row['id']),
                'expected_decisions': {i: record[bucket].get(i) for i in ids}}

    def test_comment_without_answer_restart_and_choice_preservation(self):
        self.reset_overrides()
        record = json.loads(self.request('/api/overrides'))
        aid = '7644:source-assembly:4'
        original = record['assembly_decisions'][aid]
        body = self.comment_body('assembly', {'id': aid}, 'Коментар після повернення.', record)
        self.request('/api/comment', body)
        self.stop_server()
        self.start_server()
        saved = json.loads(self.request('/api/overrides'))
        decision = saved['assembly_decisions'][aid]
        for field in ['choice', 'target', 'canonical_part', 'recorded_at']:
            self.assertEqual(decision.get(field), original.get(field))
        self.assertEqual(decision['user_comment'], body['text'])
        # A comment on an unanswered item must not invent a decision.
        cid = next(r['id'] for r in self.data['part_cases'] if r['id'] not in saved['part_decisions'])
        self.request('/api/comment', self.comment_body('part', {'id': cid}, 'Потрібен інший ракурс.'))
        saved = json.loads(self.request('/api/overrides'))
        self.assertNotIn(cid, saved['part_decisions'])
        self.assertEqual(saved['review_comments']['part:' + cid]['text'], 'Потрібен інший ракурс.')

    def test_stale_comments_and_answers_cannot_overwrite_newer_input(self):
        self.reset_overrides()
        aid = '7644:source-assembly:4'
        before = json.loads(self.request('/api/overrides'))
        first = self.comment_body('assembly', {'id': aid}, 'Новий текст.', before)
        stale = self.comment_body('assembly', {'id': aid}, 'Старий текст.', before)
        self.request('/api/comment', first)
        after = (self.folder / 'review-overrides.v1.json').read_bytes()
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.request('/api/comment', stale)
        self.assertEqual(error.exception.code, 409)
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.request('/api/override', {'kind': 'assembly', 'id': aid, 'choice': 'SOURCE_ARTIFACT',
                         'expected_decisions': first['expected_decisions'], 'expected_comment': None})
        self.assertEqual(error.exception.code, 409)
        self.assertEqual((self.folder / 'review-overrides.v1.json').read_bytes(), after)

    def test_group_answer_preserves_different_comments_and_left_identity(self):
        self.reset_overrides()
        group = next(g for g in self.reduction['part_groups'] if len(g['case_ids']) > 1)
        for index, cid in enumerate(group['case_ids']):
            self.request('/api/override', {'kind': 'part', 'id': cid, 'choice': 'UNSURE', 'note': f'Коментар {index}.'})
        self.request('/api/override', {'kind': 'part_group', 'id': group['id'], 'choice': 'SOURCE_OFFICIAL',
                                     'canonical_part': group['canonical_candidates'][0]})
        saved = json.loads(self.request('/api/overrides'))
        for index, cid in enumerate(group['case_ids']):
            d = saved['part_decisions'][cid]
            self.assertEqual(d['user_comment'], f'Коментар {index}.')
            self.assertEqual(d['canonical_part'], str(group['source_design_id']))
        # Only an explicit comment edit replaces their different comments.
        self.request('/api/comment', self.comment_body('part_group', group, 'Спільний новий коментар.'))
        self.assertTrue(all(json.loads(self.request('/api/overrides'))['part_decisions'][cid]['user_comment'] ==
                            'Спільний новий коментар.' for cid in group['case_ids']))

    def test_reference_images_outside_t083_are_exact_allowlisted_files(self):
        rel = '/repo/ArtSource/M85/Preproduction/MobileMiningPlatformSourceRebuildV1/mobile_mining_platform_source_rebuild_rev2.png'
        self.assertEqual(self.request(rel), (ROOT / rel.removeprefix('/repo/')).read_bytes())
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.request('/repo/ArtSource/M85/Preproduction/not-an-approved-reference.png')
        self.assertEqual(error.exception.code, 403)
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.request('/repo/%ZZ')
        self.assertEqual(error.exception.code, 400)

    def test_old_client_and_unlisted_candidate_cannot_write(self):
        self.reset_overrides()
        before = (self.folder / 'review-overrides.v1.json').read_bytes()
        req = urllib.request.Request(self.url + '/api/override',
              data=json.dumps({'kind': 'assembly', 'id': '7644:source-assembly:4', 'choice': 'UNSURE'}).encode(),
              headers={'Origin': self.url, 'Content-Type': 'application/json'})
        with self.assertRaises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(req)
        self.assertEqual(error.exception.code, 428)
        group = self.reduction['part_groups'][0]
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.request('/api/override', {'kind': 'part_group', 'id': group['id'],
                         'choice': 'WRONG_SINGLE_PART_PROXY', 'canonical_part': 'not_a_candidate'})
        self.assertEqual(error.exception.code, 400)
        self.assertEqual((self.folder / 'review-overrides.v1.json').read_bytes(), before)

    def test_assembly_button_without_text_and_restart(self):
        self.reset_overrides()
        aid = "7644:source-assembly:1"
        result = json.loads(self.request("/api/override", {"kind": "assembly", "id": aid,
                            "choice": "SEPARATE_EQUIPMENT", "note": ""}))
        self.assertEqual(result["saved_case_ids"], [aid])
        self.stop_server()
        self.start_server()
        record = json.loads(self.request("/api/overrides"))
        self.assertEqual(record["assembly_decisions"]["7644:source-assembly:4"],
                         self.original_data["assembly_decisions"]["7644:source-assembly:4"])
        decision = record["assembly_decisions"][aid]
        self.assertEqual(json.loads(decision["note"])["choice"], "SEPARATE_EQUIPMENT")
        self.assertEqual(decision["user_comment"], "")
        self.assertFalse(record["production_authorized"])

    def test_optional_comment_and_legacy_note(self):
        self.reset_overrides()
        row = next(x for x in self.data["assembly_cases"] if x["id"] == "7644:source-assembly:1")
        body = {"kind": "assembly", "id": row["id"], "choice": "INCLUDED_EQUIPMENT",
                "target": row["targets"][0]["id"], "note": "Залишити з машиною."}
        self.request("/api/override", body)
        saved = workbench.read(self.folder / "review-overrides.v1.json")
        self.assertEqual(saved["assembly_decisions"][row["id"]]["note"], body["note"])
        self.assertEqual(saved["assembly_decisions"][row["id"]]["user_comment"], body["note"])
        self.assertEqual(saved["assembly_decisions"][row["id"]]["provenance"]["choice"], "INCLUDED_EQUIPMENT")

    def test_group_decision_and_candidate_rebuild_conserves_every_source(self):
        self.reset_overrides()
        aid = "7644:source-assembly:1"
        self.request("/api/override", {"kind": "assembly", "id": aid, "choice": "PRODUCTION_UNIT",
                     "target": "unit.astronauts.mx81_operations_aircraft"})
        group = self.reduction["part_groups"][0]
        self.request("/api/override", {"kind": "part_group", "id": group["id"],
                     "choice": "WRONG_SINGLE_PART_PROXY", "canonical_part": group["canonical_candidates"][0]})
        record = workbench.read(self.folder / "review-overrides.v1.json")
        for cid in group["case_ids"]:
            self.assertEqual(record["part_decisions"][cid]["choice"], "WRONG_SINGLE_PART_PROXY")
        original_out = workbench.OUT
        try:
            workbench.OUT = self.folder
            import t084_reduce_review_queue as reduce
            original_reduce_out = reduce.OUT
            reduce.OUT = self.folder
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    reduce.build()
                    workbench.rebuild()
            finally:
                reduce.OUT = original_reduce_out
        finally:
            workbench.OUT = original_out
        result = workbench.read(self.folder / "reviewed-production-manifest-candidates.json")
        self.assertFalse(result["production_authorized"])
        self.assertEqual(result["status"], "NOT_AUTHORIZED")
        self.assertIn(aid, result["applied_decisions"])
        self.assertEqual(len(result["manifests"]), 34)
        enriched = workbench.read(workbench.ENRICH)
        for manifest in result["manifests"].values():
            included = {x["source_part"] for x in manifest["included_source_parts"]}
            excluded = {x["source_part"] for x in manifest["excluded_or_pending_source_parts"]}
            expected = {x["source_part"] for x in enriched["models"][manifest["set"]]["parts"]}
            self.assertFalse(included & excluded)
            self.assertEqual(included | excluded, expected)
            self.assertTrue(manifest["coverage"])
            self.assertFalse(manifest["production_authorized"])
        # Keep the server's loaded group snapshot stable for subsequent tests.
        (self.folder / 'queue-reduction.json').write_text(json.dumps(self.reduction))

    def test_mx81_target_and_context_are_exact_disjoint_source_coverage(self):
        aid = "7644:source-assembly:4"
        isolated = self.request("/api/assembly?id=" + aid).decode().splitlines()
        context = self.request("/api/assembly?id=" + aid + "&context=1").decode().splitlines()
        mapping = workbench.read(REAL / "isolation-map.json")["models"]["7644"]
        original = (ROOT / mapping["packed_rel"]).read_text().splitlines()
        target_parts, context_parts = set(), set()
        for n, owner in mapping["line_to_assembly"].items():
            index = int(n)
            if owner == aid:
                self.assertEqual(isolated[index], original[index])
                self.assertTrue(context[index].startswith("0 // omitted"))
                target_parts.add(mapping["line_to_source_part"][n])
            else:
                self.assertEqual(context[index], original[index])
                self.assertTrue(isolated[index].startswith("0 // omitted"))
                context_parts.add(mapping["line_to_source_part"][n])
        self.assertEqual(len(target_parts), 642)
        self.assertFalse(target_parts & context_parts)
        self.assertEqual(len(target_parts | context_parts), mapping["source_parts"])

    def test_missing_geometry_and_existing_safety_guards(self):
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.request("/api/assembly?id=7699:source-assembly:6")
        self.assertEqual(error.exception.code, 422)
        for body in [
            {"kind": "assembly", "id": "7644:source-assembly:1", "choice": "PRODUCTION_UNIT"},
            {"kind": "part_group", "id": self.reduction["part_groups"][0]["id"], "choice": "COMPOSITE_PROXY", "canonical_part": "4859"},
        ]:
            with self.assertRaises(urllib.error.HTTPError) as error:
                self.request("/api/override", body)
            self.assertEqual(error.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.request("/api/override", {"kind": "assembly", "id": "7644:source-assembly:1", "choice": "UNSURE"}, "https://example.org")
        self.assertEqual(error.exception.code, 403)

    def test_library_text_transport_preserves_files_and_resolves_primitives(self):
        source = ROOT / "Artifacts/T084-Library-QA/overlay/parts/48183.dat"
        raw = source.read_bytes()
        served = self.request("/overlay/parts/48183.dat")
        self.assertEqual(served, raw)
        self.assertEqual(source.read_bytes(), raw)
        primitive = ROOT / "Artifacts/T084-Library-QA/overlay/p/stud4.dat"
        self.assertEqual(self.request("/overlay/parts/stud4.dat"),
                         primitive.read_bytes())
        subpart = ROOT / "Artifacts/T084-Library-QA/overlay/parts/s/60219s01.dat"
        self.assertEqual(self.request("/overlay/parts/parts/s/60219s01.dat"), subpart.read_bytes())
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.request("/overlay/parts/no-such-review-part.dat")
        self.assertEqual(error.exception.code, 404)

    def test_ui_install_does_not_touch_data_or_decisions(self):
        before = {p.name: p.read_bytes() for p in self.folder.glob("*.json")}
        original = workbench.OUT
        try:
            workbench.OUT = self.folder
            workbench.install_ui()
        finally:
            workbench.OUT = original
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.folder.glob("*.json")})


if __name__ == "__main__":
    unittest.main(verbosity=2)
