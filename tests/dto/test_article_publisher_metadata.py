from uuid import uuid4

import pytest

from asknews_sdk.dto.news import ArticleResponse, SearchResponse


def build_article_payload(**overrides):
    payload = {
        "article_url": "https://example.com/article",
        "article_id": str(uuid4()),
        "classification": ["Politics"],
        "country": "US",
        "source_id": "example",
        "page_rank": 3,
        "domain_url": "example.com",
        "eng_title": "Example title",
        "entities": {"Person": ["Ada Lovelace"]},
        "keywords": ["example"],
        "language": "en",
        "pub_date": "2026-08-04T12:00:00+00:00",
        "summary": "Example summary.",
        "title": "Example title",
        "sentiment": 0,
    }
    payload.update(overrides)
    return payload


def test_publisher_metadata_defaults_to_none():
    assert ArticleResponse.model_validate(build_article_payload()).publisher_metadata is None


def test_publisher_metadata_explicit_null_parses_to_none():
    article = ArticleResponse.model_validate(build_article_payload(publisher_metadata=None))
    assert article.publisher_metadata is None


@pytest.mark.parametrize(
    "metadata",
    [
        {},
        {"section": "politics", "paywalled": True, "word_count": 812},
        {"tags": ["a", "b"], "nested": {"desk": {"editor": None, "score": 0.5}}},
    ],
)
def test_publisher_metadata_keeps_any_dict_as_is(metadata):
    article = ArticleResponse.model_validate(build_article_payload(publisher_metadata=metadata))
    assert article.publisher_metadata == metadata
    assert article.model_dump(mode="json")["publisher_metadata"] == metadata


def test_publisher_metadata_on_search_results():
    metadata = {"section": "world"}
    response = SearchResponse.model_validate(
        {
            "as_dicts": [
                build_article_payload(as_string_key="0", publisher_metadata=metadata),
                build_article_payload(as_string_key="1"),
            ]
        }
    )
    assert [a.publisher_metadata for a in response.as_dicts] == [metadata, None]
