from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_no_remote_ci_workflows_remain_in_engine_or_data():
    assert not list((ROOT / ".github/workflows").glob("*.y*ml"))
    assert not list((ROOT / "data/.github/workflows").glob("*.y*ml"))


def test_site_maintains_only_pages_and_newsletter_workflows():
    workflows_dir = ROOT / "site/.github/workflows"
    workflow_names = {p.name for p in workflows_dir.glob("*.y*ml")}
    assert workflow_names == {"pages.yml", "newsletter.yml"}

    pages_source = (workflows_dir / "pages.yml").read_text(encoding="utf-8")
    assert "check_artifact.py" in pages_source
    assert "upload-pages-artifact" in pages_source

    newsletter_source = (workflows_dir / "newsletter.yml").read_text(encoding="utf-8")
    assert "send_kit_newsletter.py" in newsletter_source


def test_newsletter_rejects_runs_from_forks():
    """Um PR de fork não pode alcançar a KIT_API_KEY pelo workflow_run."""
    source = (ROOT / "site/.github/workflows/newsletter.yml").read_text(encoding="utf-8")
    condition = source.split("if: >-", 1)[1].split("runs-on:", 1)[0]
    assert "workflow_run.head_repository.full_name == github.repository" in condition
    assert "workflow_run.event == 'push'" in condition
    assert "workflow_run.path == '.github/workflows/pages.yml'" in condition
    assert "pull_request" not in condition

