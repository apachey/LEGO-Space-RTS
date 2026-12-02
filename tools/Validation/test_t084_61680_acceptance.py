"""Exact-hash acceptance and fail-closed61680 physical-registration regressions."""
import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_acceptance_integrity as acceptance
import t084_61680_evidence as evidence

class Focused61680Tests(unittest.TestCase):
    def test_current_acceptance_preserves_all14_and_old_problem(self):
        receipt=acceptance.verify()
        self.assertEqual(receipt['decision'],'ACCEPT')
        self.assertEqual(receipt['historicalProblemReceiptsPreserved'],23)

    def test_acceptance_for_other_hash_cannot_be_promoted(self):
        original=acceptance.read
        def changed(path):
            data=original(path)
            if Path(path).name=='7694-acceptance-receipt.json':
                data=copy.deepcopy(data);data['glbSha256']='0'*64
            return data
        with patch.object(acceptance,'read',side_effect=changed),self.assertRaises(AssertionError):
            acceptance.verify()

    def test_historical_problem_cannot_be_overwritten(self):
        original=acceptance.read
        receipt=original(acceptance.OUT/'7694-acceptance-receipt.json')
        def changed(path):
            data=original(path)
            if Path(path)==acceptance.ROOT/receipt['snapshot']:
                data=copy.deepcopy(data)
                data['7694:unit.astronauts.t3_trike@4854e258484bdfd83a5d75517036e5f4bb552d3c66c6e8d63a3f72a4a012fd51']='ACCEPT'
            return data
        with patch.object(acceptance,'read',side_effect=changed),self.assertRaises(AssertionError):
            acceptance.verify()

    def test_all_seven_frames_preserved_without_false_registration(self):
        result=evidence.read(evidence.OUT/'61680-result.json')
        old=evidence.read(evidence.BASE/'technical-flex-evidence.json')['investigations']['installed-rod-frames']['rods']
        rods={r['source_part']:r for r in old}
        self.assertEqual(len(result['sevenSourceStations']),7)
        for station in result['sevenSourceStations']:
            self.assertEqual(station['worldFrameLdd'],rods[station['sourcePart']]['matrix'])
            self.assertFalse(station['uniquePhysicalRegistrationProved'])
            self.assertFalse(station['canonicalOriginKnown'])
        self.assertFalse(result['caseClosure']);self.assertFalse(result['production_authorized'])

    def test_no_case_removed_or_production_started_from_quantities(self):
        result=evidence.read(evidence.OUT/'61680-result.json')
        self.assertEqual((result['previousUnresolved'],result['currentUnresolved']),(90,90))
        self.assertEqual(result['newlyReady'],[])
        self.assertEqual(result['productionAssetsGenerated'],0)
        self.assertEqual(result['otherTechnicalFlexCasesInvestigated'],0)
        before=evidence.read(evidence.BASE/'dependency-graph.json')
        after=evidence.read(evidence.OUT/'dependency-graph.json')
        after.pop('focused_dependency_investigation')
        self.assertEqual(before,after)

    def test_profile_candidate_is_explicitly_rejected_not_scaled(self):
        result=evidence.read(evidence.OUT/'61680-result.json')
        self.assertIn('15303',{c['part'] for c in result['rejectedCandidates']})
        self.assertIn('loaded insertion depth',result['missingWitness'])
        self.assertIsNone(evidence.TARGET.search('0.616801'))
        self.assertIsNotNone(evidence.TARGET.search('1 16 ... 61680.dat'))

if __name__=='__main__':unittest.main()
