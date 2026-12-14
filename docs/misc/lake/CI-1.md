# Repository / windows-2022 / Python 3.13 sagt:

__________ test_post_fs_allows_confined_paths_and_internal_symlinks ___________

tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_post_fs_allows_confined_p0')

    def test_post_fs_allows_confined_paths_and_internal_symlinks(tmp_path: Path) -> None:
        """M-H5: Legitimate relative paths, '.', in-workspace '..', internal symlinks, and missing confined diffs should stay valid."""
        _require_symlinks(tmp_path)
    
        ref_dir = tmp_path / "ref_root"
        (ref_dir / "nested").mkdir(parents=True)
        (ref_dir / "nested" / "out.txt").write_text("confined-nested", encoding="utf-8")
        (ref_dir / "a" / "b").mkdir(parents=True)
        (ref_dir / "a" / "c.txt").write_text("confined-parent-norm", encoding="utf-8")
        (ref_dir / "target.txt").write_text("internal-link-payload", encoding="utf-8")
        (ref_dir / "alias.txt").write_text("internal-link-payload", encoding="utf-8")
        (ref_dir / "sub").mkdir()
        (ref_dir / "sub" / "back.txt").write_text("internal-link-payload", encoding="utf-8")
        if os.name != "nt":
            (ref_dir / "foo:bar.txt").write_text("colon-ok", encoding="utf-8")
    
        post_fs: dict[str, Any] = {
            ".": str(ref_dir),
            "nested/out.txt": str(ref_dir / "nested" / "out.txt"),
            "a/b/../c.txt": str(ref_dir / "a" / "c.txt"),
            "alias.txt": _is_symlink_predicate,
            "sub/back.txt": str(ref_dir / "target.txt"),
        }
        if os.name != "nt":
            post_fs["foo:bar.txt"] = str(ref_dir / "foo:bar.txt")
    
        ok_result = EBT(
            target=_write_confined_workspace,
            arena=TempFS(),
            post=WorldState(returns="ok", fs=post_fs),
            reporter=None,
        ).run()
        assert ok_result is not None
>       assert ok_result.evaluation is True
E       AssertionError: assert False is True
E        +  where False = RunTrace(run_id='cubie_run_ebt_d43a0fd8a98c4b61b524c40156364145', target='_write_confined_workspace', expect=True, are...rena: False, Host: True'}}})], evaluation=False, duration=0.3936016999999765, pre_quantor='all', post_quantor='exists').evaluation

tests\tests_core\tests_ebt\test_ebt_post_fs_confinement.py:434: AssertionError
___________ test_mypy_escapes_default_dot_excludes_for_pyvenv_files ___________

tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_mypy_escapes_default_dot_0')

    def test_mypy_escapes_default_dot_excludes_for_pyvenv_files(tmp_path: Path) -> None:
        """Mutant M-R7-04: AstLinter(MyPy) should check pyvenv.py and digit.py while excluding .venv and .git."""
        pkg = tmp_path / "pkg"
        venv_dir = pkg / ".venv"
        git_dir = pkg / ".git"
        venv_dir.mkdir(parents=True)
        git_dir.mkdir(parents=True)
        (pkg / "__init__.py").write_text("", encoding="utf-8")
        (pkg / "pyvenv.py").write_text(TYPED_UNREACHABLE_SOURCE, encoding="utf-8")
        (pkg / "digit.py").write_text(TYPED_UNREACHABLE_SOURCE, encoding="utf-8")
        (venv_dir / "ignored_venv.py").write_text(PRETTY_ERROR_SOURCE, encoding="utf-8")
        (git_dir / "ignored_git.py").write_text(PRETTY_ERROR_SOURCE, encoding="utf-8")
    
        linter = AstLinter(
            MyPy(
                warn_unreachable=True,
                extra_args=(f"--cache-dir={tmp_path / 'mypy-cache'}",),
            )
        )
>       diagnostics = linter.check(pkg)
                      ^^^^^^^^^^^^^^^^^

tests\tests_core\tests_linters\test_mypy_options.py:545: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
src\qb_cubie\core\linter.py:268: in check
    all_diagnostics.extend(linter.check(resolved_target))
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
src\qb_cubie\core\linters\mypy.py:72: in check
    self._guard_process_success(process, cmd)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

process = CompletedProcess(args=['D:\\a\\qb-cubie\\qb-cubie\\.venv\\Scripts\\mypy.EXE', '--show-error-codes', '--no-error-summar...File "<frozen ntpath>", line 782, in relpath\nValueError: path is on mount \'C:\', start on mount \'D:\'\n', stderr='')
cmd = ['D:\\a\\qb-cubie\\qb-cubie\\.venv\\Scripts\\mypy.EXE', '--show-error-codes', '--no-error-summary', '--warn-unreachable', '--exclude', '(?i)\\.git', ...]

    @staticmethod
    def _guard_process_success(process: subprocess.CompletedProcess[str], cmd: List[str]) -> None:
        """Accept only successful analysis (0) or reported diagnostics (1)."""
        if process.returncode not in (0, 1):
>           raise MyPy._process_error(process, cmd, "Invalid process status")
E           RuntimeError: Linter 'Mypy' failed with exit code 2: Invalid process status.
E           Command: D:\a\qb-cubie\qb-cubie\.venv\Scripts\mypy.EXE --show-error-codes --no-error-summary --warn-unreachable --exclude (?i)\.git --exclude (?i)\.venv --exclude (?i)__pycache__ --cache-dir=C:\Users\runneradmin\AppData\Local\Temp\pytest-of-runneradmin\pytest-0\test_mypy_escapes_default_dot_0\mypy-cache C:\Users\runneradmin\AppData\Local\Temp\pytest-of-runneradmin\pytest-0\test_mypy_escapes_default_dot_0\pkg
E           Stdout: Traceback (most recent call last):
E             File "D:\a\qb-cubie\qb-cubie\.venv\Lib\site-packages\mypy\__main__.py", line 16, in console_entry
E               main()
E               ~~~~^^
E             File "mypy\main.py", line 97, in main
E             File "mypy\main.py", line 1644, in process_options
E               targets = create_source_list(special_opts.files, options, fscache)
E             File "mypy\find_sources.py", line 48, in create_source_list
E             File "mypy\find_sources.py", line 121, in find_sources_in_dir
E               if matches_exclude(subpath, self.exclude, self.fscache, self.verbosity >= 2):
E             File "mypy\modulefinder.py", line 682, in matches_exclude
E             File "<frozen ntpath>", line 782, in relpath
E           ValueError: path is on mount 'C:', start on mount 'D:'
E           
E           Stderr:

src\qb_cubie\core\linters\mypy.py:145: RuntimeError
============================== warnings summary ===============================
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_standard_fs_critical_red
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_custom_fs_ignores_green
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_fs_ignore_deep_directory_green
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_fs_ignores_with_forall_green
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_fs_ignores_with_expect_false_red
  D:\a\qb-cubie\qb-cubie\src\qb_cubie\core\arenas\tempfs.py:67: UserWarning: TempFS is not intended for venv or side-package isolation; use PyVenv instead.
    warnings.warn("TempFS is not intended for venv or side-package isolation; use PyVenv instead.")

tests/tests_core/tests_ebt/test_ebt_imports.py::test_import_rehydration_instance[PyVenv]
  D:\a\qb-cubie\qb-cubie\src\qb_cubie\core\arenas\codecs.py:100: UserWarning: It is strongly recommended to use stateless static methods or classmethods. Instance rehydration via IPC is experimental and may fail for complex objects.
    return cls._extract_instance(target)

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
FAILED tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py::test_post_fs_allows_confined_paths_and_internal_symlinks - AssertionError: assert False is True
 +  where False = RunTrace(run_id='cubie_run_ebt_d43a0fd8a98c4b61b524c40156364145', target='_write_confined_workspace', expect=True, are...rena: False, Host: True'}}})], evaluation=False, duration=0.3936016999999765, pre_quantor='all', post_quantor='exists').evaluation
FAILED tests/tests_core/tests_linters/test_mypy_options.py::test_mypy_escapes_default_dot_excludes_for_pyvenv_files - RuntimeError: Linter 'Mypy' failed with exit code 2: Invalid process status.
Command: D:\a\qb-cubie\qb-cubie\.venv\Scripts\mypy.EXE --show-error-codes --no-error-summary --warn-unreachable --exclude (?i)\.git --exclude (?i)\.venv --exclude (?i)__pycache__ --cache-dir=C:\Users\runneradmin\AppData\Local\Temp\pytest-of-runneradmin\pytest-0\test_mypy_escapes_default_dot_0\mypy-cache C:\Users\runneradmin\AppData\Local\Temp\pytest-of-runneradmin\pytest-0\test_mypy_escapes_default_dot_0\pkg
Stdout: Traceback (most recent call last):
  File "D:\a\qb-cubie\qb-cubie\.venv\Lib\site-packages\mypy\__main__.py", line 16, in console_entry
    main()
    ~~~~^^
  File "mypy\main.py", line 97, in main
  File "mypy\main.py", line 1644, in process_options
    targets = create_source_list(special_opts.files, options, fscache)
  File "mypy\find_sources.py", line 48, in create_source_list
  File "mypy\find_sources.py", line 121, in find_sources_in_dir
    if matches_exclude(subpath, self.exclude, self.fscache, self.verbosity >= 2):
  File "mypy\modulefinder.py", line 682, in matches_exclude
  File "<frozen ntpath>", line 782, in relpath
ValueError: path is on mount 'C:', start on mount 'D:'

Stderr:
2 failed, 2782 passed, 35 skipped, 172 deselected, 6 warnings in 499.36s (0:08:19)
Error: Process completed with exit code 1.
