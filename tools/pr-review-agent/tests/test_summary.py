"""A review that did not fully run must never read as a clean review (found during the rollback demo)."""
from pr_reviewer.models import PRMeta
from pr_reviewer.publisher import render_summary

META = PRMeta(repo="o/r", number=1, title="t")
METRICS = {"cost_usd": 0.0, "max_cost_usd": 0.1, "seconds": 1.0, "max_seconds": 240, "llm_calls": 0}


def test_clean_review_says_no_issues():
    out = render_summary(META, [], METRICS, [], {})
    assert "No issues found." in out


def test_failed_model_call_is_not_reported_as_clean():
    out = render_summary(META, [], METRICS, ["app/x.ts: llm_error"], {})
    assert "No issues found" not in out
    assert "REVIEW INCOMPLETE" in out
    assert "app/x.ts: llm_error" in out
