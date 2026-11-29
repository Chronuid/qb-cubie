# Wheel / windows-2022 / Python 3.13 sagt:


Run python scripts/check_wheel.py dist
Processing D:\a\qb-cubie\qb-cubie\dist\qb_cubie-0.1.3-py3-none-any.whl
Collecting msgspec<0.23,>=0.22 (from qb-cubie==0.1.3)
  Downloading msgspec-0.22.0-cp313-cp313-win_amd64.whl.metadata (6.1 kB)
Collecting loky<4,>=3.7 (from qb-cubie==0.1.3)
  Downloading loky-3.7.0-py3-none-any.whl.metadata (8.4 kB)
Collecting cloudpickle<4,>=3.1.2 (from qb-cubie==0.1.3)
  Downloading cloudpickle-3.1.3-py3-none-any.whl.metadata (7.1 kB)
Collecting packaging<27,>=26.3 (from qb-cubie==0.1.3)
  Downloading packaging-26.4-py3-none-any.whl.metadata (3.5 kB)
Downloading cloudpickle-3.1.3-py3-none-any.whl (22 kB)
Downloading loky-3.7.0-py3-none-any.whl (67 kB)
Downloading msgspec-0.22.0-cp313-cp313-win_amd64.whl (192 kB)
Downloading packaging-26.4-py3-none-any.whl (140 kB)
Installing collected packages: packaging, msgspec, cloudpickle, loky, qb-cubie

Successfully installed cloudpickle-3.1.3 loky-3.7.0 msgspec-0.22.0 packaging-26.4 qb-cubie-0.1.3
No broken requirements found.
Collecting pytest==9.2.0
  Downloading pytest-9.2.0-py3-none-any.whl.metadata (7.9 kB)
Collecting colorama>=0.4 (from pytest==9.2.0)
  Downloading colorama-0.4.6-py2.py3-none-any.whl.metadata (17 kB)
Collecting iniconfig>=2 (from pytest==9.2.0)
  Downloading iniconfig-2.3.1-py3-none-any.whl.metadata (2.8 kB)
Requirement already satisfied: packaging>=24 in .\venv\Lib\site-packages (from pytest==9.2.0) (26.4)
Collecting pluggy<2,>=1.6 (from pytest==9.2.0)
  Downloading pluggy-1.7.0-py3-none-any.whl.metadata (5.0 kB)
Collecting pygments>=2.15 (from pytest==9.2.0)
  Downloading pygments-2.21.0-py3-none-any.whl.metadata (2.5 kB)
Downloading pytest-9.2.0-py3-none-any.whl (411 kB)
Downloading pluggy-1.7.0-py3-none-any.whl (27 kB)
Downloading colorama-0.4.6-py2.py3-none-any.whl (25 kB)
Downloading iniconfig-2.3.1-py3-none-any.whl (7.6 kB)
Downloading pygments-2.21.0-py3-none-any.whl (1.3 MB)
   ---------------------------------------- 1.3/1.3 MB 24.3 MB/s  0:00:00
Installing collected packages: pygments, pluggy, iniconfig, colorama, pytest

Successfully installed colorama-0.4.6 iniconfig-2.3.1 pluggy-1.7.0 pygments-2.21.0 pytest-9.2.0
No broken requirements found.
........................                                                 [100%]
24 passed in 2.83s
Processing D:\a\qb-cubie\qb-cubie\dist\qb_cubie-0.1.3-py3-none-any.whl (from qb-cubie==0.1.3)
Requirement already satisfied: msgspec<0.23,>=0.22 in .\venv\Lib\site-packages (from qb-cubie==0.1.3->qb-cubie==0.1.3) (0.22.0)
Requirement already satisfied: loky<4,>=3.7 in .\venv\Lib\site-packages (from qb-cubie==0.1.3->qb-cubie==0.1.3) (3.7.0)
Requirement already satisfied: cloudpickle<4,>=3.1.2 in .\venv\Lib\site-packages (from qb-cubie==0.1.3->qb-cubie==0.1.3) (3.1.3)
Requirement already satisfied: packaging<27,>=26.3 in .\venv\Lib\site-packages (from qb-cubie==0.1.3->qb-cubie==0.1.3) (26.4)
Collecting libcst<2,>=1.9 (from qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading libcst-1.9.0-cp313-cp313-win_amd64.whl.metadata (15 kB)
Collecting mypy<3,>=2.4.1 (from qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading mypy-2.4.1-cp313-cp313-win_amd64.whl.metadata (2.4 kB)
Collecting pylint<5,>=4.1.3 (from qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading pylint-4.1.4-py3-none-any.whl.metadata (12 kB)
Collecting pyyaml-ft>=8.0.0 (from libcst<2,>=1.9->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading pyyaml_ft-8.0.0-cp313-cp313-win_amd64.whl.metadata (8.6 kB)
Collecting typing_extensions>=4.6.0 (from mypy<3,>=2.4.1->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading typing_extensions-4.16.0-py3-none-any.whl.metadata (3.3 kB)
Collecting mypy_extensions>=1.0.0 (from mypy<3,>=2.4.1->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading mypy_extensions-1.2.0-py3-none-any.whl.metadata (1.1 kB)
Collecting pathspec>=1.0.0 (from mypy<3,>=2.4.1->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading pathspec-1.1.1-py3-none-any.whl.metadata (14 kB)
Collecting librt>=0.16.0 (from mypy<3,>=2.4.1->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading librt-0.17.0-cp313-cp313-win_amd64.whl.metadata (1.4 kB)
Collecting ast-serialize<1.0.0,>=0.12.1 (from mypy<3,>=2.4.1->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading ast_serialize-0.13.1-cp39-abi3-win_amd64.whl.metadata (1.4 kB)
Collecting astroid<=4.4,>=4.3.4 (from pylint<5,>=4.1.3->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading astroid-4.3.4-py3-none-any.whl.metadata (4.4 kB)
Requirement already satisfied: colorama>=0.4.5 in .\venv\Lib\site-packages (from pylint<5,>=4.1.3->qb-cubie==0.1.3->qb-cubie==0.1.3) (0.4.6)
Collecting dill>=0.3.6 (from pylint<5,>=4.1.3->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading dill-0.4.1-py3-none-any.whl.metadata (10 kB)
Collecting isort!=5.13,<10,>=5 (from pylint<5,>=4.1.3->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading isort-9.0.2-cp313-cp313-win_amd64.whl.metadata (11 kB)
Collecting mccabe<0.8,>=0.6 (from pylint<5,>=4.1.3->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading mccabe-0.7.0-py2.py3-none-any.whl.metadata (5.0 kB)
Collecting platformdirs>=2.2 (from pylint<5,>=4.1.3->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading platformdirs-4.14.9-py3-none-any.whl.metadata (5.7 kB)
Collecting tomlkit>=0.10.1 (from pylint<5,>=4.1.3->qb-cubie==0.1.3->qb-cubie==0.1.3)
  Downloading tomlkit-0.15.3-py3-none-any.whl.metadata (3.4 kB)
qb-cubie is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.
Downloading libcst-1.9.0-cp313-cp313-win_amd64.whl (2.1 MB)
   ---------------------------------------- 2.1/2.1 MB 32.9 MB/s  0:00:00
Downloading mypy-2.4.1-cp313-cp313-win_amd64.whl (11.4 MB)
   ---------------------------------------- 11.4/11.4 MB 115.2 MB/s  0:00:00
Downloading ast_serialize-0.13.1-cp39-abi3-win_amd64.whl (1.2 MB)
   ---------------------------------------- 1.2/1.2 MB 40.3 MB/s  0:00:00
Downloading pylint-4.1.4-py3-none-any.whl (591 kB)
   ---------------------------------------- 591.7/591.7 kB 17.2 MB/s  0:00:00
Downloading astroid-4.3.4-py3-none-any.whl (288 kB)
Downloading isort-9.0.2-cp313-cp313-win_amd64.whl (884 kB)
   ---------------------------------------- 884.9/884.9 kB 33.8 MB/s  0:00:00
Downloading mccabe-0.7.0-py2.py3-none-any.whl (7.3 kB)
Downloading dill-0.4.1-py3-none-any.whl (120 kB)
Downloading librt-0.17.0-cp313-cp313-win_amd64.whl (139 kB)
Downloading mypy_extensions-1.2.0-py3-none-any.whl (5.1 kB)
Downloading pathspec-1.1.1-py3-none-any.whl (57 kB)
Downloading platformdirs-4.14.9-py3-none-any.whl (94 kB)
Downloading pyyaml_ft-8.0.0-cp313-cp313-win_amd64.whl (158 kB)
Downloading tomlkit-0.15.3-py3-none-any.whl (55 kB)
Downloading typing_extensions-4.16.0-py3-none-any.whl (45 kB)
Installing collected packages: typing_extensions, tomlkit, pyyaml-ft, platformdirs, pathspec, mypy_extensions, mccabe, dill, astroid, ast-serialize, librt, libcst, isort, pylint, mypy

Successfully installed ast-serialize-0.13.1 astroid-4.3.4 dill-0.4.1 isort-9.0.2 libcst-1.9.0 librt-0.17.0 mccabe-0.7.0 mypy-2.4.1 mypy_extensions-1.2.0 pathspec-1.1.1 platformdirs-4.14.9 pylint-4.1.4 pyyaml-ft-8.0.0 tomlkit-0.15.3 typing_extensions-4.16.0
No broken requirements found.
........................                                                 [100%]
24 passed in 7.24s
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
8 passed in 11.53s
.....                                                                    [100%]
5 passed in 20.27s
...                                                                      [100%]
3 passed in 16.75s
....                                                                     [100%]
4 passed in 3.74s
...F                                                                     [100%]
================================== FAILURES ===================================
_ test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence _

tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-6/test_installed_two_plus_five_s0')
provider = ('http://127.0.0.1:61708', [('/api/version', None), ('/api/tags', None), ('/api/ps', None), ('/api/show', {'model': 'gemma4:12b'}), ('/api/version', None), ('/api/tags', None), ...])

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

tests\ollama_agents_installed.py:253: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

stage = {'role': 'developer', 'stage': 'calibration', 'status': 'archived', 'started_at': '2026-11-29T04:36:22.333310+00:00', ...}
runs = [{'agent_id': 'ollama-gemma4-developer', 'agent_kind': 'process', 'agent_version': 'ollama-developer-v4-jsonl-1', 'ben...eloper', 'agent_kind': 'process', 'agent_version': 'ollama-developer-v4-jsonl-1', 'benchmark': 'developer_agent', ...}]

    def _assert_stage_completed(stage, runs):
        incomplete = [
            {
                'status': run.get('status'),
                'error': run.get('error'),
                'reason': run.get('reason'),
                'process_reason': run.get('process_reason'),
                **({'phases': failed} if (failed := _failed_phases(run)) else {}),
                **{
                    key: run[key]
                    for key in ('benchmark', 'task_id', 'case_id', 'repetition', 'attempt', 'summary')
                    if key in run
                },
            }
            for run in runs
            if run.get('status') != 'completed'
        ]
        if stage.get('evidence_complete') and not incomplete:
            return
        stderr = _stderr_excerpts(stage.get('archive'))
        stderr_info = f' stderr={stderr!r}' if stderr else ''
>       raise AssertionError(
            f"stage={stage.get('stage')!r} role={stage.get('role')!r} archive={stage.get('archive')!r} "
            f"evidence_complete={stage.get('evidence_complete')!r} incomplete_runs={incomplete!r}{stderr_info}"
        )
E       AssertionError: stage='calibration' role='developer' archive='results\\developer-calibration\\680955ba42b54f0d94722b6d105c5a81' evidence_complete=True incomplete_runs=[{'status': 'infrastructure_error', 'error': None, 'reason': "Missing or invalid pytest JUnit report: [Errno 2] No such file or directory: 'C:\\\\Users\\\\RUNNER~1\\\\AppData\\\\Local\\\\Temp\\\\cubie-developer-tests-9i67nlsx\\\\pytest.xml'", 'process_reason': None, 'benchmark': 'developer_agent', 'repetition': 1}, {'status': 'infrastructure_error', 'error': None, 'reason': "Missing or invalid pytest JUnit report: [Errno 2] No such file or directory: 'C:\\\\Users\\\\RUNNER~1\\\\AppData\\\\Local\\\\Temp\\\\cubie-developer-tests-2a1u2ql3\\\\pytest.xml'", 'process_reason': None, 'benchmark': 'developer_agent', 'repetition': 2}]

tests\ollama_agents_installed.py:232: AssertionError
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
FAILED tests/ollama_agents_installed.py::test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence - AssertionError: stage='calibration' role='developer' archive='results\\developer-calibration\\680955ba42b54f0d94722b6d105c5a81' evidence_complete=True incomplete_runs=[{'status': 'infrastructure_error', 'error': None, 'reason': "Missing or invalid pytest JUnit report: [Errno 2] No such file or directory: 'C:\\\\Users\\\\RUNNER~1\\\\AppData\\\\Local\\\\Temp\\\\cubie-developer-tests-9i67nlsx\\\\pytest.xml'", 'process_reason': None, 'benchmark': 'developer_agent', 'repetition': 1}, {'status': 'infrastructure_error', 'error': None, 'reason': "Missing or invalid pytest JUnit report: [Errno 2] No such file or directory: 'C:\\\\Users\\\\RUNNER~1\\\\AppData\\\\Local\\\\Temp\\\\cubie-developer-tests-2a1u2ql3\\\\pytest.xml'", 'process_reason': None, 'benchmark': 'developer_agent', 'repetition': 2}]
1 failed, 3 passed in 31.49s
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
  File "C:\hostedtoolcache\windows\Python\3.13.17\x64\Lib\subprocess.py", line 578, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['C:\\Users\\runneradmin\\AppData\\Local\\Temp\\qb-cubie-wheel-z_asy54_\\venv\\Scripts\\python.exe', '-I', '-m', 'pytest', '-q', '--import-mode=importlib', '-c', 'C:\\Users\\runneradmin\\AppData\\Local\\Temp\\qb-cubie-wheel-z_asy54_\\pytest.ini', 'C:\\Users\\runneradmin\\AppData\\Local\\Temp\\qb-cubie-wheel-z_asy54_\\tests\\ollama_agents_installed.py']' returned non-zero exit status 1.
Error: Process completed with exit code 1.
