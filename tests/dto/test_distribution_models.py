import pytest
from pydantic import ValidationError

from asknews_sdk.dto.distribution import (
    DomainMetricsDayItem,
    DomainMetricsResponse,
    DomainMetricsTimeWindowResponse,
    HitShareItem,
    HitShareResponse,
    TopNArticlesForDomainItem,
    TopNArticlesForDomainResponse,
)


def test_top_articles_optional_fields_and_defaults():
    response = TopNArticlesForDomainResponse.model_validate(
        {
            "data": [{"article_url": "https://example.com/story", "hit_count": 1}],
            "total_count": 1,
        }
    )
    assert response.page == 1
    assert response.next_page is None
    assert response.data[0].article_id is None
    assert (
        TopNArticlesForDomainItem(article_url="url", hit_count=0, article_id=None).article_id
        is None
    )
    assert TopNArticlesForDomainResponse(data=[], total_count=0, next_page=None).next_page is None


@pytest.mark.parametrize(
    "model,payload",
    [
        (HitShareResponse, {"data": [], "total_share": 0.0}),
        (TopNArticlesForDomainResponse, {"data": [], "total_count": 0}),
    ],
)
def test_empty_responses(model, payload):
    assert model.model_validate(payload).data == []


@pytest.mark.parametrize(
    "model,payload",
    [
        (HitShareItem, {"domain": "example.com"}),
        (HitShareResponse, {"data": []}),
        (TopNArticlesForDomainItem, {"article_url": "https://example.com/story"}),
        (TopNArticlesForDomainResponse, {"data": []}),
    ],
)
def test_required_counts_and_shares(model, payload):
    with pytest.raises(ValidationError):
        model.model_validate(payload)


def test_domain_metrics_grounded_parses_and_defaults_to_zero():
    counts = {"surfaces": 12, "citations": 7, "full_text": 3}
    assert DomainMetricsResponse.model_validate({**counts, "grounded": 4}).grounded == 4
    assert DomainMetricsResponse.model_validate(counts).grounded == 0


def test_domain_metrics_timeseries_grounded_parses_and_defaults_to_zero():
    day = {"day": "2026-08-01", "surfaces": 5, "citations": 3, "full_text": 1}
    totals = {"total_surfaces": 5, "total_citations": 3, "total_full_text": 1}

    with_grounded = DomainMetricsTimeWindowResponse.model_validate(
        {"data": [{**day, "grounded": 2}], **totals, "total_grounded": 2}
    )
    assert with_grounded.data[0].grounded == 2
    assert with_grounded.total_grounded == 2

    without_grounded = DomainMetricsTimeWindowResponse.model_validate(
        {"data": [day], **totals}
    )
    assert without_grounded.data[0].grounded == 0
    assert without_grounded.total_grounded == 0
    assert DomainMetricsDayItem.model_validate(day).grounded == 0
