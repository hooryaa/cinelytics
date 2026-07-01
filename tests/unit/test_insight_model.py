from analytics.models.insight import Insight, Severity


def test_insight_fields():
    i = Insight(
        title="Test",
        category="TestCat",
        description="desc",
        why_it_matters="because",
    )
    assert i.title == "Test"
    assert i.category == "TestCat"
    assert i.severity in Severity.__members__.values() or isinstance(i.severity, str)
