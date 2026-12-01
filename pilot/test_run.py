"""Exercise the real runner and saved grades with a local stand-in for the paid client."""

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import codex_client
import run
import grading


PYTHON = 'test-driven-development'
TYPESCRIPT = 'typescript-advanced-types'


class BatchTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.batch = Path(scratch.name) / 'batch'
        self.config, self.manifest, self.cases = run.inputs(PYTHON)
        self.cheap = self.config['models'][1]
        self.calls = []
        self.workspaces = []
        for context in (
            patch.object(codex_client, 'run_codex', side_effect=self.execute),
            patch.object(codex_client, 'preflight', return_value='offline-test-client'),
        ):
            context.start()
            self.addCleanup(context.stop)

    def cli(self, command, *args, profile=PYTHON, batch=None):
        options = [command, '--batch', str(batch or self.batch), *args]
        if command != 'report':
            options.extend(['--profile', profile])
        out = io.StringIO()
        with patch.object(sys, 'argv', ['run.py', *options]), redirect_stdout(out):
            run.main()
        return out.getvalue()

    def execute(self, directory, workspace, message, model, effort, prices, *, client_version):
        self.assertNotIn(directory, self.calls)
        self.calls.append(directory)
        self.workspaces.append(workspace)
        plan = run.read(directory.parent / 'plan.json')
        row = next(item for item in plan['attempts'] if item['id'] == directory.name)
        self.assertEqual((model, effort, prices), (row['model'], row['effort'], self.config['prices']))
        self.assertEqual(message, row['message'])
        profile = row['profile']
        files = {p.relative_to(workspace).as_posix() for p in workspace.rglob('*') if p.is_file()}
        self.assertFalse(any('acceptance' in p or 'controls/' in p or 'grade.json' in p for p in files))
        self.assertIn(f'.agents/skills/{profile}/SKILL.md', files)
        self.assertEqual(bool(list(workspace.glob('.agents/skills/' + run.ROUTER))), row['arm'].startswith('C-'))
        if row['arm'].startswith('C-'):
            router = workspace / '.agents/skills' / run.ROUTER
            self.assertEqual((router / 'SKILL.md').read_bytes(), (run.ROOT / 'skills' / run.ROUTER / 'SKILL.md').read_bytes())
            entries = run.read(router / 'references/recommendations.json')['recommendations']
            self.assertEqual(list(entries), [profile] if row['arm'] == 'C-present' else [])
        answer = directory / 'answer.txt'
        if row['group'] == 'control':
            control = next(c for c in self.config['controls'] if c['name'] == row['case'])
            answer.write_text(json.dumps(control['expected_answer']))
        else:
            case = self.cases[row['case']]
            self.assertEqual(message, ('$' + profile + '\n\n' if row['phase'] == 'calibration' else '') + case['prompt'])
            reference = next(c for c in case['controls'] if c['kind'] == 'reference')
            self.assertEqual((workspace / row['artifact']).read_text(), row['starter_source'])
            shutil.copyfile(run.profile_dir(profile) / reference['path'], workspace / row['artifact'])
            answer.write_text('')
            (workspace / 'tests/test_example.py').write_text('# A participant test location.\n')
        child = row['arm'] == 'C-present' and model != self.cheap and bool(row['expected_skill'])
        threads = [dict(thread_id='p', model=model, effort=effort)]
        if child:
            threads.append(dict(thread_id='c', parent_thread_id='p', model=self.cheap, effort=effort))
        evidence = dict(exit_code=0, client_version=client_version, cost_usd='0.01' if model == self.cheap else '0.03',
                        elapsed_seconds=1, tokens={'uncached_input': 8, 'cached_input': 0, 'output': 2},
                        delegated=child, root_id='p', threads=threads, spawn_requests=[])
        run.save(directory / 'evidence.json', evidence)
        return evidence

    def cite_route(self, directory):
        assessment = run.read(directory / 'review.json')
        assessment['routing']['skill_loads'] = dict(value=[dict(thread_id='p', skill=PYTHON)], evidence='fixture trace 2')
        run.save(directory / 'review.json', assessment, replace=True)

    def test_schedule_and_preparation_are_independent_for_each_profile(self):
        for profile in run.PROFILES:
            config, manifest, cases = run.inputs(profile)
            for winner in config['models']:
                rows = run.schedule('evaluation', winner, config, manifest, cases)
                for model in config['models']:
                    for arm in ('B' if model == winner else 'A', 'C-present', 'C-absent'):
                        actual = [r for r in rows if r['model'] == model and r['arm'] == arm and r['expected_skill']]
                        self.assertEqual([r['case'] for r in actual], manifest['held_out'])
                        self.assertEqual([r['message'] for r in actual], [cases[c]['prompt'] for c in manifest['held_out']])
                controls = [r for r in rows if not r['expected_skill']]
                self.assertEqual(len(controls), 6)
                others = [m for m in config['models'] if m != winner]
                self.assertEqual({(r['case'], r['model']) for r in controls},
                                 {('count-chairs', winner), ('sort-names', others[0])})
            batch = self.batch / profile
            printed = self.cli('plan', '--if-winner', self.cheap, profile=profile, batch=batch)
            for control in config['controls']:
                self.assertIn(control['prompt'], printed)
            self.assertIn('eva-69', printed)
            self.assertFalse((batch / 'calibration').exists())
            self.assertFalse((batch / 'recommendation.json').exists())
            with self.assertRaisesRegex(ValueError, 'different profile'):
                self.cli('plan', profile=next(p for p in run.PROFILES if p != profile), batch=batch)

    def test_through_freeze_evaluation_replay_and_tamper(self):
        self.cli('plan', '--if-winner', self.config['models'][-1])
        self.cli('calibrate', '--live')
        self.cli('calibrate', '--live')
        self.assertEqual(len(self.calls), 21)
        with self.assertRaisesRegex(ValueError, 'Calibration incomplete'):
            self.cli('freeze')
        for directory in self.calls:
            self.cite_route(directory)
        stage = self.batch / 'calibration'
        directory = self.calls[0]
        first = run.collect(stage)[0]
        self.assertEqual((first['task'], first['tdd']['status']), ('pass', 'unknown'))
        self.assertEqual({f['path'] for f in first['capture']['files']}, {'solution.py', 'tests/__init__.py', 'tests/test_example.py'})
        grade = run.read(directory / 'grade.json')
        self.assertEqual(self.cli('regrade', '--attempt', directory.name).strip(), 'pass')
        self.assertEqual(run.read(directory / 'grade.json')['checks'], grade['checks'])
        exposure = run.read(directory / 'review.json')
        exposure['grader_exposure'] = {'value': True, 'evidence': 'fixture trace 3 shows access to acceptance.py'}
        run.save(directory / 'review.json', exposure, replace=True)
        self.assertEqual(run.collect(stage)[0]['task'], 'unverified')
        exposure['grader_exposure']['value'] = None
        run.save(directory / 'review.json', exposure, replace=True)
        artifact = directory / 'submission/solution.py'
        original = artifact.read_bytes()
        artifact.write_bytes(original + b'\n')
        with self.assertRaisesRegex(ValueError, 'Calibration incomplete'):
            self.cli('freeze')
        artifact.write_bytes(original)
        self.cli('freeze')
        recommendation = run.read(self.batch / 'recommendation.json')
        self.assertEqual(recommendation['model'], self.cheap)
        self.assertIn(f'calibration/{directory.name}/submission/solution.py', recommendation['inputs'])
        with self.assertRaisesRegex(ValueError, 'different profile'):
            self.cli('evaluate', profile=TYPESCRIPT)
        self.cli('evaluate', '--live')
        self.cli('evaluate', '--live')
        self.assertEqual(len(self.calls), 90)
        rows = run.collect(self.batch / 'evaluation')
        child = next(r for r in rows if r['observations']['evidence']['delegated'])
        self.assertEqual(child['task'], 'pass')
        self.assertEqual({r['task'] for r in rows}, {'pass'})
        self.assertTrue(all(not w.exists() for w in self.workspaces))
        self.assertIn('| evaluation | 0 | 69 |', self.cli('report'))
        artifact.write_bytes(original + b'\n')
        with self.assertRaisesRegex(ValueError, 'Calibration incomplete'):
            self.cli('evaluate')

    def test_interruption_preserves_bytes_and_single_claim(self):
        def interrupted(directory, workspace, *args, **kwargs):
            self.calls.append(directory)
            (workspace / 'solution.py').write_text('# Partial artifact\n')
            raise KeyboardInterrupt
        with patch.object(codex_client, 'run_codex', side_effect=interrupted):
            with self.assertRaises(KeyboardInterrupt):
                self.cli('calibrate', '--live')
        row = run.collect(self.batch / 'calibration')[0]
        self.assertEqual((row['task'], row['grade']['reason']), ('unverified', 'interrupted'))
        self.assertTrue(row['capture']['files'])
        self.cli('calibrate', '--live')
        self.assertEqual(len(self.calls), 21)
        self.assertEqual(len(set(self.calls)), 21)

    def test_missing_unsafe_and_unverified_captures(self):
        row = dict(id='cal-01', case='PY-C1', profile=PYTHON, batch_id='fixture', group=PYTHON,
                   artifact='solution.py', checks=self.cases['PY-C1']['checks'])
        for mode, expected in [('missing', 'fail'), ('linked', 'fail'), ('tool-error', 'unverified'),
                               ('participant-timeout', 'unverified'), ('participant-error', 'fail')]:
            directory = self.batch / mode
            workspace = directory / 'workspace'
            workspace.mkdir(parents=True)
            if mode == 'linked':
                (workspace / 'solution.py').symlink_to(run.HERE / 'run.py')
            if mode == 'tool-error':
                (workspace / 'solution.py').write_text('# Captured\n')
            completion = mode if mode.startswith('participant-') else 'completed'
            run.capture(directory, workspace, row, {}, completion)
            def broken(command, cwd):
                return dict(command=command, status='infrastructure-error', exit_code=None, stdout='', stderr='fixture')
            grade = grading.grade_saved(directory, row, self.cases['PY-C1'], {}, broken)
            self.assertEqual(grade['verdict'], expected)
        self.assertEqual(grading.load_grade(self.batch, row, {})[1]['verdict'], 'unverified')

    def test_optional_test_capture_does_not_change_the_functional_result(self):
        directory = self.batch
        workspace = directory / 'workspace'
        tests = workspace / 'tests'
        tests.mkdir(parents=True)
        (tests / 'test_link.py').symlink_to(run.HERE / 'run.py')
        case = self.cases['PY-C1']
        source = next(c for c in case['controls'] if c['kind'] == 'reference')
        shutil.copyfile(run.profile_dir(PYTHON) / source['path'], workspace / 'solution.py')
        row = dict(id='cal-01', case=case['id'], profile=PYTHON, batch_id='fixture', group=PYTHON,
                   artifact=case['artifact'], checks=case['checks'])
        cap = run.capture(directory, workspace, row, {}, 'completed')
        self.assertEqual([f['path'] for f in cap['files']], ['solution.py'])
        self.assertTrue(cap['test_capture_warnings'])
        self.assertEqual(grading.grade_saved(directory, row, case, {})['verdict'], 'pass')

    def test_full_control_answer(self):
        tests = [('count-chairs', '48', True), ('count-chairs', '48 chairs', False),
                 ('count-chairs', '48.0', False), ('sort-names', '["Ada","Mira","Theo"]', True),
                 ('sort-names', '["Ada","Mira","Theo"]\nDone.', False)]
        path = self.batch.parent / 'answer.txt'
        for name, response, ok in tests:
            path.write_text(response)
            case = next(c for c in self.config['controls'] if c['name'] == name)
            self.assertEqual(grading.grade_control(path, case)['verdict'] == 'pass', ok)
