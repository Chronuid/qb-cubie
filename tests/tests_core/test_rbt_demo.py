"""Manual interactive demo for RBT with HumanReviewer (automated coverage lives in test_human_reviewer_fresh_decision.py)."""

import pytest

from qb_cubie import RBT
from qb_cubie.core.rbt import HumanReviewer


@pytest.mark.skip(reason="Interactive manual demo: requires live human input via HumanReviewer.")
def test_human_reviewer_interactive_demo() -> None:
    """Demonstrate an interactive HumanReviewer prompt when run manually without skip."""
    RBT(reviewer=HumanReviewer(), check="Interactive human review demo", target="Hello There").run()

