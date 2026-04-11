"""Smoke tests: agent package loads and exposes expected structure."""


def test_agent_module_imports():
    """Agent package can be imported without error."""
    import age_of_ai_agents  # noqa: F401


def test_root_agent_exists():
    """root_agent is defined and has expected name."""
    from age_of_ai_agents import root_agent
    assert root_agent.name == "research_commander"


def test_app_exists_and_wraps_root():
    """app is defined, is an App, and wraps root_agent with valid name."""
    from google.adk.apps.app import App

    from age_of_ai_agents import app, root_agent
    assert isinstance(app, App)
    assert app.name == "age_of_ai_agents"
    assert app.root_agent is root_agent


def test_research_pipeline_structure():
    """research_commander delegates to research_campaign and code_quality_campaign."""
    from age_of_ai_agents import root_agent
    root = root_agent
    assert root.sub_agents is not None
    assert len(root.sub_agents) >= 2
    names = [a.name for a in root.sub_agents]
    assert "research_campaign" in names
    assert "code_quality_campaign" in names
    research = next(a for a in root.sub_agents if a.name == "research_campaign")
    assert len(research.sub_agents) == 3
    sub_names = [a.name for a in research.sub_agents]
    assert "intelligence_phase" in sub_names
    assert "fact_checker" in sub_names
    assert "report_writer" in sub_names
