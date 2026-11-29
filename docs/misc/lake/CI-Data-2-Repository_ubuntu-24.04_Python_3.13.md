# Repository / ubuntu-24.04 / Python 3.13 sagt:


Run uv run --no-sync python -m pytest -m "not slow" -q
........................................................................ [  3%]
.............................s.......................................... [  6%]
...........................................s............................ [ 10%]
........................................................................ [ 13%]
........................................................................ [ 17%]
........................................................................ [ 20%]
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
........................................................................ [ 58%]
........................................................................ [ 61%]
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
=================================== FAILURES ===================================
_____ test_ebt_m12_ci_workflow_full_matrix_gating_permissions_and_runners ______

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
E       AssertionError: EBT-Assert failed for step 'cubie_run_bug009_m12_full_matrix_gating_and_runners_3fe359d46b1343fba1260ce10978cd2c_0':
E       Target: inspect_gating_and_security
E         [Q-State 0] Validation: Mismatch
E           - Returns: Expected {'permissions_contents_read': True, 'wheel_needs_changes': True, 'wheel_if_full_matrix': True, 'tests_needs_changes': True, 'tests_if_full_matrix': True, 'no_active_windows_2022': True, 'expected_active_os_matrices': True} | Actual {'permissions_contents_read': True, 'wheel_needs_changes': True, 'wheel_if_full_matrix': True, 'tests_needs_changes': True, 'tests_if_full_matrix': True, 'no_active_windows_2022': False, 'expected_active_os_matrices': False} (Mismatch)

tests/tests_meta/test_ci_workflow_docs_gate.py:542: AssertionError
=============================== warnings summary ===============================
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_standard_fs_critical_red
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_custom_fs_ignores_green
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_fs_ignore_deep_directory_green
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_fs_ignores_with_forall_green
tests/tests_core/tests_ebt/test_ebt_ignores.py::test_fs_ignores_with_expect_false_red
  /home/runner/work/qb-cubie/qb-cubie/src/qb_cubie/core/arenas/tempfs.py:79: UserWarning: TempFS is not intended for venv or side-package isolation; use PyVenv instead.
    warnings.warn("TempFS is not intended for venv or side-package isolation; use PyVenv instead.")

tests/tests_core/tests_ebt/test_ebt_imports.py::test_import_rehydration_instance[PyVenv]
  /home/runner/work/qb-cubie/qb-cubie/src/qb_cubie/core/arenas/codecs.py:100: UserWarning: It is strongly recommended to use stateless static methods or classmethods. Instance rehydration via IPC is experimental and may fail for complex objects.
    return cls._extract_instance(target)

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ============================
FAILED tests/tests_meta/test_ci_workflow_docs_gate.py::test_ebt_m12_ci_workflow_full_matrix_gating_permissions_and_runners - AssertionError: EBT-Assert failed for step 'cubie_run_bug009_m12_full_matrix_gating_and_runners_3fe359d46b1343fba1260ce10978cd2c_0':
Target: inspect_gating_and_security
  [Q-State 0] Validation: Mismatch
    - Returns: Expected {'permissions_contents_read': True, 'wheel_needs_changes': True, 'wheel_if_full_matrix': True, 'tests_needs_changes': True, 'tests_if_full_matrix': True, 'no_active_windows_2022': True, 'expected_active_os_matrices': True} | Actual {'permissions_contents_read': True, 'wheel_needs_changes': True, 'wheel_if_full_matrix': True, 'tests_needs_changes': True, 'tests_if_full_matrix': True, 'no_active_windows_2022': False, 'expected_active_os_matrices': False} (Mismatch)
1 failed, 2079 passed, 12 skipped, 102 deselected, 6 warnings in 321.48s (0:05:21)
Error: Process completed with exit code 1.
