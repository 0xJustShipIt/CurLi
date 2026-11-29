"""CurLi Backend Unified Test Runner.

Executes all 5 automated verification stages:
  Stage 1: Code Quality & Linting (ruff check & format)
  Stage 2: LeetCode Platform Tests (unit & API)
  Stage 3: Codeforces Platform Tests (unit & API)
  Stage 4: CodeChef Platform Tests (unit & API)
  Stage 5: Full Health & Regression Suite

Usage:
    python scripts/run_tests.py
"""

import subprocess
import sys


def run_stage(stage_num: int, name: str, cmd: list[str]) -> bool:
    print("\n========================================================")
    print(f"  Stage {stage_num}: {name}")
    print(f"  Command: {' '.join(cmd)}")
    print("========================================================")
    result = subprocess.run(cmd)
    if result.returncode == 0:
        print(f"--> [Stage {stage_num} PASSED]: {name}")
        return True
    else:
        print(f"--> [Stage {stage_num} FAILED]: {name}")
        return False


def main() -> None:
    print("\nStarting CurLi Backend Test Verification Pipeline...")

    stages = [
        (
            1,
            "Ruff Lint Checks",
            [sys.executable, "-m", "ruff", "check", "."],
        ),
        (
            1,
            "Ruff Formatting Verification",
            [sys.executable, "-m", "ruff", "format", "--check", "."],
        ),
        (
            2,
            "LeetCode Platform Tests",
            [
                sys.executable,
                "-m",
                "pytest",
                "tests/integrations/coding/test_leetcode.py",
                "tests/test_coding_api.py",
                "-k",
                "leetcode",
                "-q",
            ],
        ),
        (
            3,
            "Codeforces Platform Tests",
            [
                sys.executable,
                "-m",
                "pytest",
                "tests/integrations/coding/test_codeforces.py",
                "tests/test_coding_api.py",
                "-k",
                "codeforces",
                "-q",
            ],
        ),
        (
            4,
            "CodeChef Platform Tests",
            [
                sys.executable,
                "-m",
                "pytest",
                "tests/integrations/coding/test_codechef.py",
                "tests/test_coding_api.py",
                "-k",
                "codechef",
                "-q",
            ],
        ),
        (
            5,
            "Full Health & Regression Suite",
            [sys.executable, "-m", "pytest", "-q"],
        ),
    ]

    all_passed = True
    for stage_num, name, cmd in stages:
        passed = run_stage(stage_num, name, cmd)
        if not passed:
            all_passed = False
            break

    print("\n========================================================")
    if all_passed:
        print("  RESULT: ALL TEST STAGES PASSED (BACKEND PASSED)")
        print("========================================================\n")
        sys.exit(0)
    else:
        print("  RESULT: ONE OR MORE STAGES FAILED")
        print("========================================================\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
