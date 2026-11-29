# Repository / windows-2022 / Python 3.14 sagt;


Run uv run --no-sync python -m pytest -m "not slow" -q
...F.................................................................... [  3%]
.............................s.......................................... [  6%]
..............FF.s...................................................... [ 10%]
...................ssssss....ssss....................................... [ 13%]
...............................F.F............ssssssssssssssssssssssssss [ 17%]
ssssssssssssss.......................................................... [ 20%]
........................................................................ [ 24%]
........................................................................ [ 27%]
........................................................................ [ 30%]
........................................................................ [ 34%]
........................................................................ [ 37%]
........................................................................ [ 41%]
........................................................................ [ 44%]
........................................................................ [ 48%]
........................................................................ [ 51%]
........................................................................ [ 55%]
...................................s.................................... [ 58%]
........................................................s............... [ 61%]
........................................................................ [ 65%]
.......................................................s..s..s..s..s..s. [ 68%]
......................s..s..s..s........................................ [ 72%]
........................................................................ [ 75%]
........................................................................ [ 79%]
........................................................................ [ 82%]
........................................................................ [ 86%]
........................................................................ [ 89%]
....................F................................................... [ 92%]
........................................................................ [ 96%]
........................................................................ [ 99%]
....                                                                     [100%]
================================== FAILURES ===================================
___________________________ test_docs_code_examples ___________________________

    def test_docs_code_examples() -> None:
        """Verifies that all documentation code examples follow Cubie conventions."""
        DocEnsurance(
            pattern=CUBIE_DOC_STYLE,
            rules=REPO_DOC_RULES,  # type: ignore[arg-type]
            excludes=DOC_EXCLUDES,
>       ).run()
          ^^^^^
E       AssertionError: 
E       --- Service Report (D:\a\qb-cubie\qb-cubie) ---
E       - [DOC-OUT] D:\a\qb-cubie\qb-cubie\docs\services\GUIDE_Service-Core.md:238: Output mismatch: expected 'WorkspaceView-Checks: (True, True, True, True, False)', got 'WorkspaceView-Checks: (True, True, True, False, False)'. (D:\a\qb-cubie\qb-cubie\docs\services\GUIDE_Service-Core.md::isolated:89)

tests\test_doc_ensurance.py:41: AssertionError
______________ test_relocate_link_handles_symlinked_base_prefix _______________

tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0')

    def test_relocate_link_handles_symlinked_base_prefix(tmp_path):
        real_dir, alias_dir = _symlink_alias(tmp_path)
        real_base = real_dir / "base_env"
        alias_base = alias_dir / "base_env"
        (real_base / "bin").mkdir(parents=True)
        body = real_base / "alias-body.py"
        body.write_text(f"#!{real_base}/bin/python\nprint('ok')\n", encoding="utf-8")
        body.chmod(0o755)
    
        clone = tmp_path / "clone"
        (clone / "bin").mkdir(parents=True)
        clone_body = clone / "alias-body.py"
        clone_body.write_bytes(body.read_bytes())
        clone_body.chmod(0o755)
        script_link = clone / "bin" / "tool"
        script_link.symlink_to(body)
    
        _relocation.relocate_scripts(alias_base, clone)
>       assert Path(os.readlink(script_link)).resolve() == clone_body.resolve()
E       AssertionError: assert WindowsPath('//?/C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py') == WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py')
E        +  where WindowsPath('//?/C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py') = resolve()
E        +    where resolve = WindowsPath('//?/C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py').resolve
E        +      where WindowsPath('//?/C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py') = Path('\\\\?\\C:\\Users\\runneradmin\\AppData\\Local\\Temp\\pytest-of-runneradmin\\pytest-0\\test_relocate_link_handles_sym0\\clone\\alias-body.py')
E        +        where '\\\\?\\C:\\Users\\runneradmin\\AppData\\Local\\Temp\\pytest-of-runneradmin\\pytest-0\\test_relocate_link_handles_sym0\\clone\\alias-body.py' = <built-in function readlink>(WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/bin/tool'))
E        +          where <built-in function readlink> = os.readlink
E        +  and   WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py') = resolve()
E        +    where resolve = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py').resolve

tests\tests_core\tests_arenas\test_ci_platform_stage1.py:164: AssertionError
___________ test_relocate_link_strips_win32_extended_length_prefix ____________

tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_strips_win30')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x000002569DAFBE70>

    def test_relocate_link_strips_win32_extended_length_prefix(tmp_path, monkeypatch):
        base = tmp_path / "base_env"
        (base / "bin").mkdir(parents=True)
        body = base / "alias-body.py"
        body.write_text(f"#!{base}/bin/python\nprint('ok')\n", encoding="utf-8")
        body.chmod(0o755)
    
        clone = tmp_path / "clone"
        (clone / "bin").mkdir(parents=True)
        clone_body = clone / "alias-body.py"
        clone_body.write_bytes(body.read_bytes())
        clone_body.chmod(0o755)
        script_link = clone / "bin" / "tool"
        try:
            script_link.symlink_to(body)
        except OSError as exc:
            pytest.skip(f"Symlink creation unavailable on this host: {exc}")
    
        original_readlink = os.readlink
        monkeypatch.setattr(
            _relocation.os,
            "readlink",
            lambda path: f"\\\\?\\{original_readlink(path)}" if Path(path) == script_link else original_readlink(path),
        )
    
>       _relocation.relocate_scripts(base, clone)

tests\tests_core\tests_arenas\test_ci_platform_stage1.py:199: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
src\qb_cubie\core\arenas\_relocation.py:17: in relocate_scripts
    _relocate(script, base, clone.absolute())
src\qb_cubie\core\arenas\_relocation.py:31: in _relocate
    _relocate_link(script, base, clone)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

script = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_strips_win30/clone/bin/tool')
base = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_strips_win30/base_env')
clone = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_strips_win30/clone')

    def _relocate_link(script: Path, base: Path, clone: Path) -> None:
        target = _readlink_target(script)
        if not target.is_absolute():
            target = script.parent / target
        if (rel := _relative_to_base(target, base)) is not None:
            script.unlink()
            target = clone / rel
            script.symlink_to(target)
        if not target.resolve().is_relative_to(clone.resolve()):
>           raise _unsupported(script)
E           RuntimeError: Unsupported console entry point cannot be relocated safely: tool. Use a base without this launcher and invoke its module with the clone's Python.

src\qb_cubie\core\arenas\_relocation.py:68: RuntimeError
_ test_hydration_error_preserves_backslash_destination_without_escaping[tempfs-nested-parent] _

arena = <qb_cubie.core.arenas.tempfs.TempFS object at 0x000002569E06D9D0>
state = WorldState(args=None, kwargs=None, arena=None, fs={'nested\\sub/../../outside': 'C:\\Users\\runneradmin\\AppData\\Loca...pytest-0\\test_hydration_error_preserves1\\source.txt'}, returns=UNSPECIFIED, expect=True, raises=None, exception=None)
tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves1')
destination = 'nested\\sub/../../outside', entrypoint = 'ebt', expect = True

    def _assert_rejected(arena, state, tmp_path, destination, *, entrypoint="ebt", expect=True):
        marker = tmp_path / "target-called"
        scratch = tmp_path / "scratch"
        original_entries = set(scratch.iterdir())
    
        def target():
            marker.write_text("executed", encoding="utf-8")
            return True
    
        case = EBT(arena=arena, target=target, pre=state, post=WorldState(returns=True),
                   expect=expect, reporter=None)
        try:
>           with pytest.raises(ValueError) as caught:
                 ^^^^^^^^^^^^^^^^^^^^^^^^^
E           Failed: DID NOT RAISE ValueError

tests\tests_core\tests_arenas\test_ebt_hydration_boundaries.py:61: Failed

During handling of the above exception, another exception occurred:

arena = <qb_cubie.core.arenas.tempfs.TempFS object at 0x000002569E06D9D0>
tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves1')
destination_kind = 'nested-parent'

    @pytest.mark.parametrize("destination_kind", ["absolute", "nested-parent"])
    def test_hydration_error_preserves_backslash_destination_without_escaping(
        arena, tmp_path, destination_kind,
    ):
        source = tmp_path / "source.txt"
        source.write_text("payload", encoding="utf-8")
        destination = (
            f"{tmp_path / 'outside'}\\target"
            if destination_kind == "absolute"
            else r"nested\sub/../../outside"
        )
>       message = _assert_rejected(arena, WorldState(fs={destination: str(source)}), tmp_path, destination)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\tests_core\tests_arenas\test_ebt_hydration_boundaries.py:405: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

arena = <qb_cubie.core.arenas.tempfs.TempFS object at 0x000002569E06D9D0>
state = WorldState(args=None, kwargs=None, arena=None, fs={'nested\\sub/../../outside': 'C:\\Users\\runneradmin\\AppData\\Loca...pytest-0\\test_hydration_error_preserves1\\source.txt'}, returns=UNSPECIFIED, expect=True, raises=None, exception=None)
tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves1')
destination = 'nested\\sub/../../outside', entrypoint = 'ebt', expect = True

    def _assert_rejected(arena, state, tmp_path, destination, *, entrypoint="ebt", expect=True):
        marker = tmp_path / "target-called"
        scratch = tmp_path / "scratch"
        original_entries = set(scratch.iterdir())
    
        def target():
            marker.write_text("executed", encoding="utf-8")
            return True
    
        case = EBT(arena=arena, target=target, pre=state, post=WorldState(returns=True),
                   expect=expect, reporter=None)
        try:
            with pytest.raises(ValueError) as caught:
                if entrypoint == "standalone":
                    arena.run(target, (), {}, state)
                else:
                    case.run()
            # Diagnose the offending mapping, not just a generic filesystem error.
            message = str(caught.value)
            assert str(destination) in message
            return message
        finally:
>           assert not marker.exists(), "Invalid hydration must fail before target execution"
E           AssertionError: Invalid hydration must fail before target execution
E           assert not True
E            +  where True = exists()
E            +    where exists = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves1/target-called').exists

tests\tests_core\tests_arenas\test_ebt_hydration_boundaries.py:71: AssertionError
_ test_hydration_error_preserves_backslash_destination_without_escaping[pyvenv-nested-parent] _

arena = <qb_cubie.core.arenas.pyvenv.PyVenv object at 0x000002569DDEE7B0>
state = WorldState(args=None, kwargs=None, arena=None, fs={'nested\\sub/../../outside': 'C:\\Users\\runneradmin\\AppData\\Loca...pytest-0\\test_hydration_error_preserves3\\source.txt'}, returns=UNSPECIFIED, expect=True, raises=None, exception=None)
tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves3')
destination = 'nested\\sub/../../outside', entrypoint = 'ebt', expect = True

    def _assert_rejected(arena, state, tmp_path, destination, *, entrypoint="ebt", expect=True):
        marker = tmp_path / "target-called"
        scratch = tmp_path / "scratch"
        original_entries = set(scratch.iterdir())
    
        def target():
            marker.write_text("executed", encoding="utf-8")
            return True
    
        case = EBT(arena=arena, target=target, pre=state, post=WorldState(returns=True),
                   expect=expect, reporter=None)
        try:
>           with pytest.raises(ValueError) as caught:
                 ^^^^^^^^^^^^^^^^^^^^^^^^^
E           Failed: DID NOT RAISE ValueError

tests\tests_core\tests_arenas\test_ebt_hydration_boundaries.py:61: Failed

During handling of the above exception, another exception occurred:

arena = <qb_cubie.core.arenas.pyvenv.PyVenv object at 0x000002569DDEE7B0>
tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves3')
destination_kind = 'nested-parent'

    @pytest.mark.parametrize("destination_kind", ["absolute", "nested-parent"])
    def test_hydration_error_preserves_backslash_destination_without_escaping(
        arena, tmp_path, destination_kind,
    ):
        source = tmp_path / "source.txt"
        source.write_text("payload", encoding="utf-8")
        destination = (
            f"{tmp_path / 'outside'}\\target"
            if destination_kind == "absolute"
            else r"nested\sub/../../outside"
        )
>       message = _assert_rejected(arena, WorldState(fs={destination: str(source)}), tmp_path, destination)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests\tests_core\tests_arenas\test_ebt_hydration_boundaries.py:405: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

arena = <qb_cubie.core.arenas.pyvenv.PyVenv object at 0x000002569DDEE7B0>
state = WorldState(args=None, kwargs=None, arena=None, fs={'nested\\sub/../../outside': 'C:\\Users\\runneradmin\\AppData\\Loca...pytest-0\\test_hydration_error_preserves3\\source.txt'}, returns=UNSPECIFIED, expect=True, raises=None, exception=None)
tmp_path = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves3')
destination = 'nested\\sub/../../outside', entrypoint = 'ebt', expect = True

    def _assert_rejected(arena, state, tmp_path, destination, *, entrypoint="ebt", expect=True):
        marker = tmp_path / "target-called"
        scratch = tmp_path / "scratch"
        original_entries = set(scratch.iterdir())
    
        def target():
            marker.write_text("executed", encoding="utf-8")
            return True
    
        case = EBT(arena=arena, target=target, pre=state, post=WorldState(returns=True),
                   expect=expect, reporter=None)
        try:
            with pytest.raises(ValueError) as caught:
                if entrypoint == "standalone":
                    arena.run(target, (), {}, state)
                else:
                    case.run()
            # Diagnose the offending mapping, not just a generic filesystem error.
            message = str(caught.value)
            assert str(destination) in message
            return message
        finally:
>           assert not marker.exists(), "Invalid hydration must fail before target execution"
E           AssertionError: Invalid hydration must fail before target execution
E           assert not True
E            +  where True = exists()
E            +    where exists = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves3/target-called').exists

tests\tests_core\tests_arenas\test_ebt_hydration_boundaries.py:71: AssertionError
_____ test_ebt_m12_ci_workflow_full_matrix_gating_permissions_and_runners _____

    def test_ebt_m12_ci_workflow_full_matrix_gating_permissions_and_runners() -> None:
        """Mutant M12: wheel & tests jobs gate on run_full_matrix, permissions stay read-only, windows-2022 stays off."""
    
        def inspect_gating_and_security() -> dict[str, bool]:
            text = CI_WORKFLOW_PATH.read_text(encoding="utf-8")
            perms = "\n".join(_extract_top_section(text, "permissions"))
            jobs = _extract_jobs_blocks(text)
            wheel = jobs.get("wheel", "")
            tests_job = jobs.get("tests", "")
            active_lines = [_strip_yaml_comment(line) for line in text.splitlines()]
            active_os_lines = [line.strip() for line in active_lines if line.strip().startswith("os:")]
            return {
                "permissions_contents_read": bool(re.search(r"contents:\s*read\b", perms)),
                "wheel_needs_changes": bool(re.search(r"needs:\s*changes\b", wheel)),
                "wheel_if_full_matrix": "needs.changes.outputs.run_full_matrix == 'true'" in wheel,
                "tests_needs_changes": bool(re.search(r"needs:\s*changes\b", tests_job)),
                "tests_if_full_matrix": "needs.changes.outputs.run_full_matrix == 'true'" in tests_job,
                "no_active_windows_2022": all("windows-2022" not in line for line in active_lines),
                "expected_active_os_matrices": active_os_lines
                == ["os: [ubuntu-24.04, macos-15]", "os: [ubuntu-24.04, macos-15]"],
            }
    
        EBT(
            target=inspect_gating_and_security,
            post=WorldState(
                returns={
                    "permissions_contents_read": True,
                    "wheel_needs_changes": True,
                    "wheel_if_full_matrix": True,
                    "tests_needs_changes": True,
                    "tests_if_full_matrix": True,
                    "no_active_windows_2022": True,
                    "expected_active_os_matrices": True,
                }
            ),
            custom_id="bug009_m12_full_matrix_gating_and_runners",
>       ).run()
          ^^^^^
E       AssertionError: EBT-Assert failed for step 'cubie_run_bug009_m12_full_matrix_gating_and_runners_2a22d1aabc294b2380b17adf98178b70_0':
E       Target: inspect_gating_and_security
E         [Q-State 0] Validation: Mismatch
E           - Returns: Expected {'permissions_contents_read': True, 'wheel_needs_changes': True, 'wheel_if_full_matrix': True, 'tests_needs_changes': True, 'tests_if_full_matrix': True, 'no_active_windows_2022': True, 'expected_active_os_matrices': True} | Actual {'permissions_contents_read': True, 'wheel_needs_changes': True, 'wheel_if_full_matrix': True, 'tests_needs_changes': True, 'tests_if_full_matrix': True, 'no_active_windows_2022': False, 'expected_active_os_matrices': False} (Mismatch)

tests\tests_meta\test_ci_workflow_docs_gate.py:542: AssertionError
============================== warnings summary ===============================
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_standard_fs_critical_red
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_custom_fs_ignores_green
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_fs_ignore_deep_directory_green
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_fs_ignores_with_forall_green
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_fs_ignores_with_expect_false_red
  D:\a\qb-cubie\qb-cubie\src\qb_cubie\core\arenas\tempfs.py:79: UserWarning: TempFS is not intended for venv or side-package isolation; use PyVenv instead.
    warnings.warn("TempFS is not intended for venv or side-package isolation; use PyVenv instead.")

tests/tests_core/tests_ebt/test_ebt_imports.py::test_import_rehydration_instance[PyVenv]
  D:\a\qb-cubie\qb-cubie\src\qb_cubie\core\arenas\codecs.py:100: UserWarning: It is strongly recommended to use stateless static methods or classmethods. Instance rehydration via IPC is experimental and may fail for complex objects.
    return cls._extract_instance(target)

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
FAILED tests/test_doc_ensurance.py::test_docs_code_examples - AssertionError: 
--- Service Report (D:\a\qb-cubie\qb-cubie) ---
- [DOC-OUT] D:\a\qb-cubie\qb-cubie\docs\services\GUIDE_Service-Core.md:238: Output mismatch: expected 'WorkspaceView-Checks: (True, True, True, True, False)', got 'WorkspaceView-Checks: (True, True, True, False, False)'. (D:\a\qb-cubie\qb-cubie\docs\services\GUIDE_Service-Core.md::isolated:89)
FAILED tests/tests_core/tests_arenas/test_ci_platform_stage1.py::test_relocate_link_handles_symlinked_base_prefix - AssertionError: assert WindowsPath('//?/C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py') == WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py')
 +  where WindowsPath('//?/C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py') = resolve()
 +    where resolve = WindowsPath('//?/C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py').resolve
 +      where WindowsPath('//?/C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py') = Path('\\\\?\\C:\\Users\\runneradmin\\AppData\\Local\\Temp\\pytest-of-runneradmin\\pytest-0\\test_relocate_link_handles_sym0\\clone\\alias-body.py')
 +        where '\\\\?\\C:\\Users\\runneradmin\\AppData\\Local\\Temp\\pytest-of-runneradmin\\pytest-0\\test_relocate_link_handles_sym0\\clone\\alias-body.py' = <built-in function readlink>(WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/bin/tool'))
 +          where <built-in function readlink> = os.readlink
 +  and   WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py') = resolve()
 +    where resolve = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_relocate_link_handles_sym0/clone/alias-body.py').resolve
FAILED tests/tests_core/tests_arenas/test_ci_platform_stage1.py::test_relocate_link_strips_win32_extended_length_prefix - RuntimeError: Unsupported console entry point cannot be relocated safely: tool. Use a base without this launcher and invoke its module with the clone's Python.
FAILED tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py::test_hydration_error_preserves_backslash_destination_without_escaping[tempfs-nested-parent] - AssertionError: Invalid hydration must fail before target execution
assert not True
 +  where True = exists()
 +    where exists = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves1/target-called').exists
FAILED tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py::test_hydration_error_preserves_backslash_destination_without_escaping[pyvenv-nested-parent] - AssertionError: Invalid hydration must fail before target execution
assert not True
 +  where True = exists()
 +    where exists = WindowsPath('C:/Users/runneradmin/AppData/Local/Temp/pytest-of-runneradmin/pytest-0/test_hydration_error_preserves3/target-called').exists
FAILED tests/tests_meta/test_ci_workflow_docs_gate.py::test_ebt_m12_ci_workflow_full_matrix_gating_permissions_and_runners - AssertionError: EBT-Assert failed for step 'cubie_run_bug009_m12_full_matrix_gating_and_runners_2a22d1aabc294b2380b17adf98178b70_0':
Target: inspect_gating_and_security
  [Q-State 0] Validation: Mismatch
    - Returns: Expected {'permissions_contents_read': True, 'wheel_needs_changes': True, 'wheel_if_full_matrix': True, 'tests_needs_changes': True, 'tests_if_full_matrix': True, 'no_active_windows_2022': True, 'expected_active_os_matrices': True} | Actual {'permissions_contents_read': True, 'wheel_needs_changes': True, 'wheel_if_full_matrix': True, 'tests_needs_changes': True, 'tests_if_full_matrix': True, 'no_active_windows_2022': False, 'expected_active_os_matrices': False} (Mismatch)
6 failed, 2022 passed, 64 skipped, 102 deselected, 6 warnings in 598.57s (0:09:58)
Error: Process completed with exit code 1.
