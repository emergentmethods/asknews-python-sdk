import inspect
from urllib.parse import parse_qs
from uuid import uuid4

import pytest
from polyfactory.factories.pydantic_factory import ModelFactory
from respx import MockRouter

from asknews_sdk.api.storylines import AsyncStorylinesAPI, StorylinesAPI
from asknews_sdk.client import APIClient, AsyncAPIClient
from asknews_sdk.dto.stories import StoriesResponse, StoryResponse


class MockStoryResponse(ModelFactory[StoryResponse]):
    ...


class MockStoriesResponse(ModelFactory[StoriesResponse]):
    ...


@pytest.fixture
def sync_storylines_api(sync_api_client: APIClient):
    return StorylinesAPI(sync_api_client)


@pytest.fixture
def async_storylines_api(async_api_client: AsyncAPIClient):
    return AsyncStorylinesAPI(async_api_client)


def test_sync_storylines_api_get_storyline(
    sync_storylines_api: StorylinesAPI, response_mock: MockRouter
):
    story_id = uuid4()
    mock_response = MockStoryResponse.build()

    mocked_route = response_mock.get(f"/v1/storylines/{story_id}").respond(
        content=mock_response.model_dump_json()
    )

    response = sync_storylines_api.get_storyline(
        story_id,
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, StoryResponse)
    assert response.__content_type__ == mock_response.__content_type__
    assert response.model_dump() == mock_response.model_dump()

    assert mocked_route.called
    assert mocked_route.calls.last.request.url.path == f"/v1/storylines/{story_id}"
    assert mocked_route.calls.last.request.method == "GET"
    assert mocked_route.calls.last.request.headers["accept"] == StoryResponse.__content_type__
    assert mocked_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert parse_qs(mocked_route.calls.last.request.url.query.decode()) == {
        "expand_updates": ["True"],
        "max_updates": ["5"],
        "max_articles": ["5"],
        "reddit": ["0"],
        "citation_method": ["brackets"],
        "condense_auxillary_updates": ["False"],
    }
    assert mocked_route.calls.last.response.status_code == 200


async def test_async_storylines_api_get_storyline(
    async_storylines_api: AsyncStorylinesAPI, response_mock: MockRouter
):
    story_id = uuid4()
    mock_response = MockStoryResponse.build()

    mocked_route = response_mock.get(f"/v1/storylines/{story_id}").respond(
        content=mock_response.model_dump_json()
    )

    response = await async_storylines_api.get_storyline(
        story_id,
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, StoryResponse)
    assert response.__content_type__ == mock_response.__content_type__
    assert response.model_dump() == mock_response.model_dump()

    assert mocked_route.called
    assert mocked_route.calls.last.request.url.path == f"/v1/storylines/{story_id}"
    assert mocked_route.calls.last.request.method == "GET"
    assert mocked_route.calls.last.request.headers["accept"] == StoryResponse.__content_type__
    assert mocked_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert parse_qs(mocked_route.calls.last.request.url.query.decode()) == {
        "expand_updates": ["True"],
        "max_updates": ["5"],
        "max_articles": ["5"],
        "reddit": ["0"],
        "citation_method": ["brackets"],
        "condense_auxillary_updates": ["False"],
    }
    assert mocked_route.calls.last.response.status_code == 200


def test_sync_storylines_api_search_storylines(
    sync_storylines_api: StorylinesAPI, response_mock: MockRouter
):
    query = "bitcoin"
    mock_response = MockStoriesResponse.build()

    mocked_route = response_mock.get("/v1/storylines").respond(
        content=mock_response.model_dump_json()
    )

    response = sync_storylines_api.search_storylines(
        query,
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, StoriesResponse)
    assert response.__content_type__ == mock_response.__content_type__
    assert response.model_dump() == mock_response.model_dump()

    assert mocked_route.called
    assert mocked_route.calls.last.request.url.path == "/v1/storylines"
    assert mocked_route.calls.last.request.method == "GET"
    assert mocked_route.calls.last.request.headers["accept"] == StoriesResponse.__content_type__
    assert mocked_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert parse_qs(mocked_route.calls.last.request.url.query.decode()) == {
        "query": [query],
        "limit": ["10"],
        "expand_updates": ["False"],
        "max_updates": ["2"],
        "max_articles": ["5"],
        "reddit": ["0"],
        "method": ["kw"],
        "similarity_score_threshold": ["0.75"],
        "provocative": ["all"],
        "obj_type": ["story"],
        "citation_method": ["brackets"],
        "strategy": ["default"],
    }
    assert mocked_route.calls.last.response.status_code == 200


async def test_async_storylines_api_search_storylines(
    async_storylines_api: AsyncStorylinesAPI, response_mock: MockRouter
):
    query = "bitcoin"
    mock_response = MockStoriesResponse.build()

    mocked_route = response_mock.get("/v1/storylines").respond(
        content=mock_response.model_dump_json()
    )

    response = await async_storylines_api.search_storylines(
        query,
        http_headers={
            "custom-header": "custom-value",
        }
    )

    assert isinstance(response, StoriesResponse)
    assert response.__content_type__ == mock_response.__content_type__
    assert response.model_dump() == mock_response.model_dump()

    assert mocked_route.called
    assert mocked_route.calls.last.request.url.path == "/v1/storylines"
    assert mocked_route.calls.last.request.method == "GET"
    assert mocked_route.calls.last.request.headers["accept"] == StoriesResponse.__content_type__
    assert mocked_route.calls.last.request.headers["custom-header"] == "custom-value"
    assert parse_qs(mocked_route.calls.last.request.url.query.decode()) == {
        "query": [query],
        "limit": ["10"],
        "expand_updates": ["False"],
        "max_updates": ["2"],
        "max_articles": ["5"],
        "reddit": ["0"],
        "method": ["kw"],
        "similarity_score_threshold": ["0.75"],
        "provocative": ["all"],
        "obj_type": ["story"],
        "citation_method": ["brackets"],
        "strategy": ["default"],
    }
    assert mocked_route.calls.last.response.status_code == 200



def test_sync_storylines_api_search_storylines_sends_each_continent(
    sync_storylines_api: StorylinesAPI, response_mock: MockRouter
):
    mocked_route = response_mock.get("/v1/storylines").respond(
        content=MockStoriesResponse.build().model_dump_json()
    )

    sync_storylines_api.search_storylines(
        continent=["Europe", "Middle East"], similarity_score_threshold=0.5
    )

    sent = parse_qs(mocked_route.calls.last.request.url.query.decode())
    assert sent["continent"] == ["Europe", "Middle East"]
    assert sent["similarity_score_threshold"] == ["0.5"]


@pytest.mark.parametrize(
    "story_id,path",
    [
        ("../news/search", "/v1/storylines/..%2Fnews%2Fsearch"),
        ("..", "/v1/storylines/%2E%2E"),
        ("a-url-safe-title", "/v1/storylines/a-url-safe-title"),
    ],
)
def test_sync_storylines_api_get_storyline_keeps_story_id_in_one_segment(
    sync_storylines_api: StorylinesAPI, response_mock: MockRouter, story_id: str, path: str
):
    mocked_route = response_mock.get(url__regex=r"/v1/.*").respond(
        content=MockStoryResponse.build().model_dump_json()
    )

    sync_storylines_api.get_storyline(story_id)

    assert mocked_route.calls.last.request.url.raw_path.split(b"?")[0] == path.encode()


@pytest.mark.parametrize("api", [StorylinesAPI, AsyncStorylinesAPI])
def test_similarity_score_threshold_is_keyword_only(api):
    parameter = inspect.signature(api.search_storylines).parameters["similarity_score_threshold"]

    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
