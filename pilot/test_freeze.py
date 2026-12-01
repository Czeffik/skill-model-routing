"""Exercise independent freezes using explicitly synthetic, temporary calibration evidence."""

import io
import shutil
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import codex_client
import grading
import run


TS, PY = 'typescript-advanced-types', 'test-driven-development'


class FreezeTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        # Functional verifier controls have their own acceptance runs. Only the
        # binding between profile, evidence and decision is under test here.
        signature = patch.object(run, 'signature', side_effect=lambda m: {'fixture-grader': m['profile']})
        signature.start()
        self.addCleanup(signature.stop)

    def cli(self, command, batch, profile):
        out = io.StringIO()
        with patch.object(sys, 'argv', ['run.py', command, '--batch', str(batch), '--profile', profile]):
            with redirect_stdout(out):
                run.main()
        return out.getvalue()

    def calibration(self, profile, name, qualifying_costs):
        batch = self.root / name
        config, manifest, cases = run.inputs(profile)
        batch_id = run.batch_identity(batch, profile, create=True)
        plan = run.build_plan('calibration', batch_id, config, manifest, cases, version='fixture-client')
        stage = batch / 'calibration'
        stage.mkdir()
        run.save(stage / 'plan.json', plan)
        for row in plan['attempts']:
            directory = stage / row['id']
            directory.mkdir()
            index = manifest['calibration'].index(row['case'])
            costs = qualifying_costs.get(row['model'])
            passed = costs is not None or index != 2
            case = cases[row['case']]
            kind = 'reference' if passed else 'mutant'
            control = next(c for c in case['controls'] if c['kind'] == kind)
            with tempfile.TemporaryDirectory() as work:
                source = Path(work) / case['artifact']
                source.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(run.profile_dir(profile) / control['path'], source)
                cap = run.capture(directory, Path(work), row, {}, 'completed')
            checks = [{'id': key, 'status': 'fail' if key == control.get('check') else 'pass'}
                      for key in row['checks']]
            run.save(directory / 'grade.json', dict(
                grading.identity(row), verdict='pass' if passed else 'fail', reason='Synthetic decision fixture',
                checks=checks, capture_hash=grading.fingerprint(cap), grader_signature=grading.fingerprint(plan['signatures'])))
            review = run.template(row, [])
            review['routing']['skill_loads'] = {
                'value': [{'thread_id': 'parent', 'skill': profile}], 'evidence': 'Synthetic direct-route fixture'}
            run.save(directory / 'review.json', review)
            run.save(directory / 'evidence.json', dict(
                exit_code=0, client_version='fixture-client', cost_usd=costs[index] if costs else '0.0001',
                root_id='parent', delegated=False, threads=[dict(thread_id='parent', model=row['model'],
                                                                 effort=row['effort'])]))
        return batch

    def test_one_profile_can_finish_without_a_winner_while_the_other_continues(self):
        config, _, _ = run.inputs(PY)
        py_model = config['models'][1]
        ts_model = config['models'][0]
        stopped = self.calibration(TS, 'ts-stopped', {})
        python = self.calibration(PY, 'python', {py_model: ['0.02'] * 3})
        self.cli('freeze', python, PY)
        with self.assertRaisesRegex(ValueError, 'No recommendation'):
            self.cli('freeze', stopped, TS)
        with self.assertRaisesRegex(ValueError, 'No recommendation'):
            self.cli('evaluate', stopped, TS)
        self.assertFalse((stopped / 'recommendation.json').exists())
        self.assertFalse((stopped / 'evaluation').exists())
        self.assertIn('Planned top-level requests: 69', self.cli('evaluate', python, PY))

        # In a different branch both profiles qualify, each with its own model.
        typescript = self.calibration(TS, 'ts-qualified', {ts_model: ['0.03'] * 3})
        self.cli('freeze', typescript, TS)
        ts_freeze = run.read(typescript / 'recommendation.json')
        py_freeze = run.read(python / 'recommendation.json')
        self.assertEqual((ts_freeze['model'], py_freeze['model']), (ts_model, py_model))
        run.save(typescript / 'recommendation.json', py_freeze, replace=True)
        with self.assertRaisesRegex(ValueError, 'differs from the frozen recommendation'):
            self.cli('evaluate', typescript, TS)
        self.assertIn('Planned top-level requests: 69', self.cli('evaluate', python, PY))

    def test_tied_whole_request_costs_require_complete_qualifier_evidence(self):
        config, _, _ = run.inputs(TS)
        first, last = config['models'][0], config['models'][-1]
        batch = self.calibration(TS, 'tied', {first: ['0.01', '0.04', '0.10'], last: ['0.05'] * 3})
        stage = batch / 'calibration'
        row = next(r for r in run.collect(stage) if r['model'] == first)
        evidence_path = stage / row['id'] / 'evidence.json'
        evidence = run.read(evidence_path)
        run.save(evidence_path, dict(evidence, cost_usd=None), replace=True)
        with self.assertRaisesRegex(ValueError, 'missing whole-attempt cost'):
            self.cli('freeze', batch, TS)
        run.save(evidence_path, evidence, replace=True)
        self.cli('freeze', batch, TS)
        frozen = run.read(batch / 'recommendation.json')
        self.assertEqual((frozen['model'], frozen['mean_usd_per_pass']), (min(first, last), '0.05'))
        # Even a price change which leaves the winning model intact invalidates the freeze.
        run.save(evidence_path, dict(evidence, cost_usd='0.02'), replace=True)
        with self.assertRaisesRegex(ValueError, 'differs from the frozen recommendation'):
            self.cli('evaluate', batch, TS)
        run.save(evidence_path, evidence, replace=True)
        with patch.object(run, 'signature', return_value={'fixture-grader': 'changed'}):
            with self.assertRaisesRegex(ValueError, 'inputs changed'):
                self.cli('evaluate', batch, TS)

    def test_two_launchers_claim_the_same_attempt_once(self):
        config, manifest, cases = run.inputs(PY)
        plan = run.build_plan('calibration', 'fixture-batch', config, manifest, cases, version='fixture-client')
        plan['attempts'] = plan['attempts'][:1]
        stage = self.root / 'calibration'
        ready = threading.Barrier(2)
        # Both launchers have selected the still-pending ID before either may claim it.
        def setup(*_):
            ready.wait(timeout=10)

        def client(directory, *args, **kwargs):
            evidence = {'exit_code': 0, 'client_version': 'fixture-client', 'cost_usd': '0.01'}
            run.save(directory / 'evidence.json', evidence)
            return evidence

        with patch.object(run, 'setup_workspace', side_effect=setup), redirect_stdout(io.StringIO()):
            with patch.object(codex_client, 'run_codex', side_effect=client) as launch:
                with ThreadPoolExecutor(2) as pool:
                    futures = [pool.submit(run.launch, stage, plan, cases) for _ in range(2)]
                    for future in futures:
                        future.result(timeout=15)
                launch.assert_called_once()
        self.assertEqual([r['cost_usd'] for r in run.collect(stage)], ['0.01'])
