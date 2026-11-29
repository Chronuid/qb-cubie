# Wheel / windows-2022 / Python 3.14 sagt:

24 passed in 7.88s
Processing D:\a\qb-cubie\qb-cubie\dist\qb_cubie-0.1.3-py3-none-any.whl (from qb-cubie==0.1.3)
Requirement already satisfied: msgspec<0.23,>=0.22 in .\venv\Lib\site-packages (from qb-cubie==0.1.3->qb-cubie==0.1.3) (0.22.0)
Requirement already satisfied: loky<4,>=3.7 in .\venv\Lib\site-packages (from qb-cubie==0.1.3->qb-cubie==0.1.3) (3.7.0)
Requirement already satisfied: cloudpickle<4,>=3.1.2 in .\venv\Lib\site-packages (from qb-cubie==0.1.3->qb-cubie==0.1.3) (3.1.3)
Requirement already satisfied: packaging<27,>=26.3 in .\venv\Lib\site-packages (from qb-cubie==0.1.3->qb-cubie==0.1.3) (26.4)
Requirement already satisfied: pytest<10,>=9.2 in .\venv\Lib\site-packages (from qb-cubie==0.1.3->qb-cubie==0.1.3) (9.2.0)
Requirement already satisfied: colorama>=0.4 in .\venv\Lib\site-packages (from pytest<10,>=9.2->qb-cubie==0.1.3->qb-cubie==0.1.3) (0.4.6)
Requirement already satisfied: iniconfig>=2 in .\venv\Lib\site-packages (from pytest<10,>=9.2->qb-cubie==0.1.3->qb-cubie==0.1.3) (2.3.1)
Requirement already satisfied: pluggy<2,>=1.6 in .\venv\Lib\site-packages (from pytest<10,>=9.2->qb-cubie==0.1.3->qb-cubie==0.1.3) (1.7.0)
Requirement already satisfied: pygments>=2.15 in .\venv\Lib\site-packages (from pytest<10,>=9.2->qb-cubie==0.1.3->qb-cubie==0.1.3) (2.21.0)
qb-cubie is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.
No broken requirements found.
........                                                                 [100%]
8 passed in 12.18s
.....                                                                    [100%]
5 passed in 22.92s
...                                                                      [100%]
3 passed in 18.77s
....                                                                     [100%]
4 passed in 3.92s
...F                                                                     [100%]
================================== FAILURES ===================================
_ test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence _

tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-6/test_installed_two_plus_five_s0')
provider = ('http://127.0.0.1:49700', [('/api/version', None), ('/api/tags', None), ('/api/ps', None), ('/api/show', {'model': 'gemma4:12b'}), ('/api/version', None), ('/api/tags', None), ...])

    def test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence(tmp_path, provider):
        from cubie_benchmarks.reporting.archives import read_archive
        from ollama_agents.pilot.live import measure_smoke
    
        endpoint, calls = provider
        root = tmp_path / 'calibrated study'
        study = measure_smoke(root, endpoint=endpoint, exploratory=True)
        assert study['study_kind'] == 'exploratory' and study['human_admission'] is False
        assert [stage['stage'] for stage in study['stages']] == ['calibration', 'calibration', 'pilot', 'pilot']
        counts = []
        model_calls = 0
        for stage in study['stages']:
            archive = root / stage['archive']
            runs = read_archive(archive)['runs']
            counts.append(len(runs))
>           _assert_stage_completed(stage, runs)

tests\ollama_agents_installed.py:226: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

stage = {'role': 'developer', 'stage': 'calibration', 'status': 'archived', 'started_at': '2026-11-29T03:15:16.984337+00:00', ...}
runs = [{'agent_id': 'ollama-gemma4-developer', 'agent_kind': 'process', 'agent_version': 'ollama-developer-v4-jsonl-1', 'ben...eloper', 'agent_kind': 'process', 'agent_version': 'ollama-developer-v4-jsonl-1', 'benchmark': 'developer_agent', ...}]

    def _assert_stage_completed(stage, runs):
        incomplete = [
            {
                'status': run.get('status'),
                'error': run.get('error'),
                **{
                    key: run[key]
                    for key in ('benchmark', 'task_id', 'case_id', 'repetition', 'attempt', 'summary')
                    if key in run
                },
            }
            for run in runs
            if run.get('status') != 'completed'
        ]
>       assert stage.get('evidence_complete') and not incomplete, (
            f"stage={stage.get('stage')!r} role={stage.get('role')!r} archive={stage.get('archive')!r} "
            f"evidence_complete={stage.get('evidence_complete')!r} incomplete_runs={incomplete!r}"
        )
E       AssertionError: stage='calibration' role='developer' archive='results\\developer-calibration\\2fe83e71945b4e24bda6e8e72b389af5' evidence_complete=True incomplete_runs=[{'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 1}, {'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 2}]
E       assert (True and not [{'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 1}, {'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 2}])
E        +  where True = <built-in method get of dict object at 0x000001D34BC5B780>('evidence_complete')
E        +    where <built-in method get of dict object at 0x000001D34BC5B780> = {'role': 'developer', 'stage': 'calibration', 'status': 'archived', 'started_at': '2026-11-29T03:15:16.984337+00:00', ...}.get

tests\ollama_agents_installed.py:205: AssertionError
---------------------------- Captured stderr call -----------------------------
Starting reviewer-calibration
Archived reviewer-calibration: 4 attempts
Starting developer-calibration
Archived developer-calibration: 2 attempts
Starting reviewer-pilot
Archived reviewer-pilot: 10 attempts
Starting developer-pilot
Archived developer-pilot: 5 attempts
=========================== short test summary info ===========================
FAILED tests/ollama_agents_installed.py::test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence - AssertionError: stage='calibration' role='developer' archive='results\\developer-calibration\\2fe83e71945b4e24bda6e8e72b389af5' evidence_complete=True incomplete_runs=[{'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 1}, {'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 2}]
assert (True and not [{'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 1}, {'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 2}])
 +  where True = <built-in method get of dict object at 0x000001D34BC5B780>('evidence_complete')
 +    where <built-in method get of dict object at 0x000001D34BC5B780> = {'role': 'developer', 'stage': 'calibration', 'status': 'archived', 'started_at': '2026-11-29T03:15:16.984337+00:00', ...}.get
1 failed, 3 passed in 32.63s
Traceback (most recent call last):
  File "D:\a\qb-cubie\qb-cubie\scripts\check_wheel.py", line 119, in <module>
    main()
    ~~~~^^
  File "D:\a\qb-cubie\qb-cubie\scripts\check_wheel.py", line 114, in main
    run("-m", "pytest", "-q", "--import-mode=importlib", "-c", str(config),
    ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        str(tests / "ollama_agents_installed.py"))
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\a\qb-cubie\qb-cubie\scripts\check_wheel.py", line 84, in run
    subprocess.run(
    ~~~~~~~~~~~~~~^
        [str(python), "-I", *arguments], cwd=root, env=environment,
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        check=True, timeout=timeout,
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "C:\hostedtoolcache\windows\Python\3.14.10\x64\Lib\subprocess.py", line 578, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['C:\\Users\\runneradmin\\AppData\\Local\\Temp\\qb-cubie-wheel-3hdigjsc\\venv\\Scripts\\python.exe', '-I', '-m', 'pytest', '-q', '--import-mode=importlib', '-c', 'C:\\Users\\runneradmin\\AppData\\Local\\Temp\\qb-cubie-wheel-3hdigjsc\\pytest.ini', 'C:\\Users\\runneradmin\\AppData\\Local\\Temp\\qb-cubie-wheel-3hdigjsc\\tests\\ollama_agents_installed.py']' returned non-zero exit status 1.
Error: Process completed with exit code 1.
