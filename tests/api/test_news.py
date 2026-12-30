from uuid import uuid4

import pytest
from polyfactory.factories.pydantic_factory import ModelFactory
from respx import MockRouter

from asknews_sdk import dto
from asknews_sdk.api.news import AsyncNewsAPI, NewsAPI
from asknews_sdk.client import APIClient, AsyncAPIClient
from asknews_sdk.dto.base import Article
from asknews_sdk.dto.chat import ForecastResponse
from asknews_sdk.dto.deepnews import (
    CreateDeepNewsResponseStreamSourceBatchNewsEntry,
    CreateDeepNewsResponseStreamSourcesNewsSource,
    DeepNewsSources,
)
from asknews_sdk.dto.news import (
    ArticleResponse,
    GraphResponse,
    SearchResponse,
    SourceReportResponse,
)
from asknews_sdk.errors import ResourceNotFoundError
from asknews_sdk.response import APIResponse, AsyncAPIResponse
from tests.test_wikidata_entities import build_article_payload


class MockArticleResponse(ModelFactory[ArticleResponse]):
    ...

class MockSearchResponse(ModelFactory[SearchResponse]):
    ...

class MockSourceReportResponse(ModelFactory[SourceReportResponse]):
    ...

class MockForecastResponse(ModelFactory[ForecastResponse]):
    ...


@pytest.fixture
def sync_news_api(sync_api_client: APIClient):
    return NewsAPI(sync_api_client)


@pytest.fixture
def async_news_api(async_api_client: AsyncAPIClient):
    return AsyncNewsAPI(async_api_client)


def test_sync_news_api_get_article(sync_news_api: NewsAPI, response_mock: MockRouter):
    article_id = uuid4()
    mock_article = MockArticleResponse.build(article_id=article_id)

    mock_route = response_mock.get(f"/v1/news/{article_id}").respond(
        content=mock_article.model_dump_json()
    )

    response = sync_news_api.get_article(
        article_id,
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, ArticleResponse)
    assert response.__content_type__ == mock_article.__content_type__
    assert response.model_dump() == mock_article.model_dump()

    assert mock_route.called
    assert mock_route.calls.last.request.url.path == f"/v1/news/{article_id}"
    assert mock_route.calls.last.request.headers["accept"] == ArticleResponse.__content_type__
    assert mock_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert mock_route.calls.last.response.status_code == 200

    mock_route = response_mock.get(f"/v1/news/{article_id}").respond(
        json={"code": ResourceNotFoundError.code, "detail": ResourceNotFoundError.detail},
        status_code=404
    )

    with pytest.raises(ResourceNotFoundError) as exc_info:
        sync_news_api.get_article(article_id)

    assert isinstance(exc_info.value.response, APIResponse)
    assert exc_info.value.code == ResourceNotFoundError.code
    assert exc_info.value.detail == ResourceNotFoundError.detail

    assert mock_route.called
    assert mock_route.calls.last.request.url.path == f"/v1/news/{article_id}"
    assert mock_route.calls.last.request.headers["accept"] == ArticleResponse.__content_type__
    assert mock_route.calls.last.response.status_code == 404


async def test_async_news_api_get_article(async_news_api: AsyncNewsAPI, response_mock: MockRouter):
    article_id = uuid4()
    mock_article = MockArticleResponse.build(article_id=article_id)

    mock_route = response_mock.get(f"/v1/news/{article_id}").respond(
        content=mock_article.model_dump_json()
    )

    response = await async_news_api.get_article(
        article_id,
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, ArticleResponse)
    assert response.__content_type__ == mock_article.__content_type__
    assert response.model_dump() == mock_article.model_dump()

    assert mock_route.called
    assert mock_route.calls.last.request.url.path == f"/v1/news/{article_id}"
    assert mock_route.calls.last.request.method == "GET"
    assert mock_route.calls.last.request.headers["accept"] == ArticleResponse.__content_type__
    assert mock_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert mock_route.calls.last.response.status_code == 200

    mock_route = response_mock.get(f"/v1/news/{article_id}").respond(
        json={"code": ResourceNotFoundError.code, "detail": ResourceNotFoundError.detail},
        status_code=404
    )

    with pytest.raises(ResourceNotFoundError) as exc_info:
        await async_news_api.get_article(article_id)

    assert isinstance(exc_info.value.response, AsyncAPIResponse)
    assert exc_info.value.code == ResourceNotFoundError.code
    assert exc_info.value.detail == ResourceNotFoundError.detail

    assert mock_route.called
    assert mock_route.calls.last.request.url.path == f"/v1/news/{article_id}"
    assert mock_route.calls.last.request.method == "GET"
    assert mock_route.calls.last.request.headers["accept"] == ArticleResponse.__content_type__
    assert mock_route.calls.last.response.status_code == 404


@pytest.mark.parametrize("podcasts", ["include", "only", "none"])
def test_sync_news_api_search_news(
    sync_news_api: NewsAPI, response_mock: MockRouter, podcasts: str
):
    mock_search_response = MockSearchResponse.build()

    mock_route = response_mock.get("/v1/news/search").respond(
        content=mock_search_response.model_dump_json()
    )

    response = sync_news_api.search_news(
        "query",
        podcasts=podcasts,
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, SearchResponse)
    assert response.__content_type__ == mock_search_response.__content_type__
    assert response.model_dump() == mock_search_response.model_dump()

    assert mock_route.called
    assert mock_route.calls.last.request.url.path == "/v1/news/search"
    assert mock_route.calls.last.request.url.params["podcasts"] == podcasts
    assert mock_route.calls.last.request.method == "GET"
    assert mock_route.calls.last.request.headers["accept"] == SearchResponse.__content_type__
    assert mock_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert mock_route.calls.last.response.status_code == 200


@pytest.mark.parametrize("podcasts", ["include", "only", "none"])
async def test_async_news_api_search_news(
    async_news_api: AsyncNewsAPI, response_mock: MockRouter, podcasts: str
):
    mock_search_response = MockSearchResponse.build()

    mock_route = response_mock.get("/v1/news/search").respond(
        content=mock_search_response.model_dump_json()
    )

    response = await async_news_api.search_news(
        "query",
        podcasts=podcasts,
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, SearchResponse)
    assert response.__content_type__ == mock_search_response.__content_type__
    assert response.model_dump() == mock_search_response.model_dump()

    assert mock_route.called
    assert mock_route.calls.last.request.url.path == "/v1/news/search"
    assert mock_route.calls.last.request.url.params["podcasts"] == podcasts
    assert mock_route.calls.last.request.method == "GET"
    assert mock_route.calls.last.request.headers["accept"] == SearchResponse.__content_type__
    assert mock_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert mock_route.calls.last.response.status_code == 200


@pytest.mark.parametrize(
    "wikidata_entities",
    [
        None,
        {},
        {
            "Person": [
                {
                    "title": "Ada Lovelace",
                    "qid": "Q7259",
                    "relevance": 0.97,
                    "description": "English mathematician and writer",
                    "source_mention": "Lovelace",
                    "source_mentions": ["Lovelace", "Ada Lovelace"],
                }
            ],
            "Organization": [{"title": "Analytical Engine", "qid": "Q332676", "relevance": 0.6}],
        },
    ],
)
async def test_async_news_api_search_news_wikidata_entities(
    async_news_api: AsyncNewsAPI, response_mock: MockRouter, wikidata_entities
):
    """`wikidata_entities` survives parsing of a structured search_news response."""
    mock_search_response = MockSearchResponse.build(as_string=None)
    payload = mock_search_response.model_dump(mode="json")
    payload["as_dicts"] = [build_article_payload(wikidata_entities=wikidata_entities)]

    mock_route = response_mock.get("/v1/news/search").respond(json=payload)

    response = await async_news_api.search_news("query", return_type="dicts")

    assert isinstance(response, SearchResponse)
    dumped_article = response.model_dump(mode="json", exclude_none=True)["as_dicts"][0]

    if wikidata_entities is None:
        assert response.as_dicts[0].wikidata_entities is None
        assert "wikidata_entities" not in dumped_article
    else:
        assert dumped_article["wikidata_entities"] == wikidata_entities

    assert mock_route.called


def test_sync_news_api_search_news_omitted_wikidata_entities(
    sync_news_api: NewsAPI, response_mock: MockRouter
):
    """An API response predating the property still parses, yielding None."""
    mock_search_response = MockSearchResponse.build(as_string=None)
    payload = mock_search_response.model_dump(mode="json")
    article_payload = build_article_payload()
    article_payload.pop("wikidata_entities", None)
    payload["as_dicts"] = [article_payload]

    mock_route = response_mock.get("/v1/news/search").respond(json=payload)

    response = sync_news_api.search_news("query", return_type="dicts")

    assert isinstance(response, SearchResponse)
    assert response.as_dicts[0].wikidata_entities is None
    assert mock_route.called


def test_sync_news_api_search_news_omits_paywalled_by_default(
    sync_news_api: NewsAPI, response_mock: MockRouter
):
    mock_route = response_mock.get("/v1/news/search").respond(json={})

    sync_news_api.search_news("query", premium=True)

    params = mock_route.calls.last.request.url.params
    assert "paywalled" not in params
    assert params["premium"] == "True"


async def test_async_news_api_search_news_omits_paywalled_by_default(
    async_news_api: AsyncNewsAPI, response_mock: MockRouter
):
    mock_route = response_mock.get("/v1/news/search").respond(json={})

    await async_news_api.search_news("query", premium=True)

    params = mock_route.calls.last.request.url.params
    assert "paywalled" not in params
    assert params["premium"] == "True"


@pytest.mark.parametrize("paywalled", ["include", "only", "none"])
def test_sync_news_api_search_news_sends_paywalled(
    sync_news_api: NewsAPI, response_mock: MockRouter, paywalled: str
):
    mock_route = response_mock.get("/v1/news/search").respond(json={})

    sync_news_api.search_news("query", paywalled=paywalled)

    assert mock_route.calls.last.request.url.params.get_list("paywalled") == [paywalled]


@pytest.mark.parametrize("paywalled", ["include", "only", "none"])
async def test_async_news_api_search_news_sends_paywalled(
    async_news_api: AsyncNewsAPI, response_mock: MockRouter, paywalled: str
):
    mock_route = response_mock.get("/v1/news/search").respond(json={})

    await async_news_api.search_news("query", paywalled=paywalled)

    assert mock_route.calls.last.request.url.params.get_list("paywalled") == [paywalled]


SYNC_POSITIONAL_PARAMS = (
    "query n_articles start_timestamp end_timestamp time_filter return_type historical method "
    "similarity_score_threshold offset categories doc_start_delimiter doc_end_delimiter "
    "provocative reporting_voice domain_url bad_domain_url page_rank diversify_sources strategy "
    "hours_back string_guarantee string_guarantee_op reverse_string_guarantee entity_guarantee "
    "entity_guarantee_op reverse_entity_guarantee return_graphs return_geo countries "
    "countries_blacklist languages continents sentiment premium authors try_cache geo_lat geo_lon "
    "geo_radius geo_polygon sort_by podcasts"
).split()

ASYNC_POSITIONAL_PARAMS = [
    {
        "entity_guarantee_op": "reverse_entity_guarantee",
        "reverse_entity_guarantee": "entity_guarantee_op",
    }.get(name, name)
    for name in SYNC_POSITIONAL_PARAMS
]


@pytest.mark.parametrize("appended", [[], ["paywalled"]])
def test_sync_news_api_search_news_positional_arguments(
    sync_news_api: NewsAPI, response_mock: MockRouter, appended: list
):
    mock_route = response_mock.get("/v1/news/search").respond(json={})
    names = SYNC_POSITIONAL_PARAMS + appended

    sync_news_api.search_news(*(f"value-of-{name}" for name in names))

    assert dict(mock_route.calls.last.request.url.params) == {
        name: f"value-of-{name}" for name in names
    }


@pytest.mark.parametrize("appended", [[], ["paywalled"]])
async def test_async_news_api_search_news_positional_arguments(
    async_news_api: AsyncNewsAPI, response_mock: MockRouter, appended: list
):
    mock_route = response_mock.get("/v1/news/search").respond(json={})
    names = ASYNC_POSITIONAL_PARAMS + appended

    await async_news_api.search_news(*(f"value-of-{name}" for name in names))

    assert dict(mock_route.calls.last.request.url.params) == {
        name: f"value-of-{name}" for name in names
    }


def test_sync_news_api_search_news_results_carry_paywalled(
    sync_news_api: NewsAPI, response_mock: MockRouter
):
    response_mock.get("/v1/news/search").respond(
        json={
            "as_dicts": [
                build_article_payload(paywalled=True),
                build_article_payload(paywalled=False),
                build_article_payload(),
            ]
        }
    )

    response = sync_news_api.search_news("query", return_type="dicts")

    assert [article.paywalled for article in response.as_dicts] == [True, False, False]
    for article in response.as_dicts:
        assert isinstance(article, dto.NewsSearchResultItem)
        assert isinstance(article, dto.SearchResponseDictItem)


@pytest.mark.parametrize("container", [list, tuple])
def test_search_response_accepts_search_response_dict_items(container):
    item = dto.SearchResponseDictItem.model_validate(build_article_payload())

    response = SearchResponse(as_dicts=container([item]))

    assert isinstance(response.as_dicts[0], dto.NewsSearchResultItem)
    assert response.as_dicts[0].paywalled is False
    assert response.as_dicts[0].model_dump(exclude={"paywalled"}) == item.model_dump()


def test_search_response_loads_strict_json():
    body = SearchResponse(as_dicts=[build_article_payload()]).model_dump_json()

    assert SearchResponse.model_validate_json(body, strict=True).as_dicts


LABELLED_ARTICLE = build_article_payload(paywalled=True)


@pytest.mark.parametrize(
    ("model", "payload"),
    [
        (ArticleResponse, LABELLED_ARTICLE),
        (Article, LABELLED_ARTICLE),
        (dto.SearchResponseDictItem, LABELLED_ARTICLE),
        (
            GraphResponse,
            {"full_graph": {}, "disambiguations": [], "articles": [LABELLED_ARTICLE]},
        ),
        (DeepNewsSources, {"news": [LABELLED_ARTICLE], "web": [], "charts": []}),
        (CreateDeepNewsResponseStreamSourcesNewsSource, {"data": LABELLED_ARTICLE}),
        (
            CreateDeepNewsResponseStreamSourceBatchNewsEntry,
            {"source_id": "1", "source": LABELLED_ARTICLE},
        ),
        (
            ForecastResponse,
            {
                **MockForecastResponse.build(sources=[]).model_dump(mode="json"),
                "sources": [LABELLED_ARTICLE],
            },
        ),
    ],
)
def test_other_article_responses_have_no_paywalled(model, payload: dict):
    parsed = model.model_validate(payload)

    assert '"paywalled":' not in parsed.model_dump_json()


def test_sync_news_api_source_report(sync_news_api: NewsAPI, response_mock: MockRouter):
    mock_source_report_response = MockSourceReportResponse.build()

    mock_route = response_mock.get("/v1/sources").respond(
        content=mock_source_report_response.model_dump_json()
    )

    response = sync_news_api.get_sources_report(
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, SourceReportResponse)
    assert response.__content_type__ == mock_source_report_response.__content_type__
    assert response.model_dump() == mock_source_report_response.model_dump()

    assert mock_route.called
    assert mock_route.calls.last.request.url.path == "/v1/sources"
    assert mock_route.calls.last.request.method == "GET"
    assert mock_route.calls.last.request.headers["accept"] == SourceReportResponse.__content_type__
    assert mock_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert mock_route.calls.last.response.status_code == 200


async def test_async_news_api_source_report(
    async_news_api: AsyncNewsAPI, response_mock: MockRouter
):
    mock_source_report_response = MockSourceReportResponse.build()

    mock_route = response_mock.get("/v1/sources").respond(
        content=mock_source_report_response.model_dump_json()
    )

    response = await async_news_api.get_sources_report(
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, SourceReportResponse)
    assert response.__content_type__ == mock_source_report_response.__content_type__
    assert response.model_dump() == mock_source_report_response.model_dump()

    assert mock_route.called
    assert mock_route.calls.last.request.url.path == "/v1/sources"
    assert mock_route.calls.last.request.method == "GET"
    assert mock_route.calls.last.request.headers["accept"] == SourceReportResponse.__content_type__
    assert mock_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert mock_route.calls.last.response.status_code == 200
