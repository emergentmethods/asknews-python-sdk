from typing import Dict, List, Literal, Optional, Union
from uuid import UUID

from asknews_sdk.api.base import BaseAPI
from asknews_sdk.client import APIClient, AsyncAPIClient
from asknews_sdk.dto.stories import StoriesResponse, StoryResponse


class StorylinesAPI(BaseAPI[APIClient]):
    """
    Storylines API

    A storyline clusters multi-source coverage of one development and tracks it over
    time as a log of updates, each with its own coverage, sentiment and entity
    analytics. To find articles about a query, use `news.search_news` instead.

    https://docs.asknews.app/en/reference#tag--storylines
    """

    def search_storylines(
        self,
        query: Optional[str] = None,
        categories: Optional[
            List[
                Literal[
                    "Politics",
                    "Economy",
                    "Finance",
                    "Science",
                    "Technology",
                    "Sports",
                    "Climate",
                    "Environment",
                    "Culture",
                    "Entertainment",
                    "Business",
                    "Health",
                    "International",
                ]
            ]
        ] = None,
        uuids: Optional[List[UUID]] = None,
        start_timestamp: Optional[int] = None,
        end_timestamp: Optional[int] = None,
        sort_by: Optional[
            Literal["published", "coverage", "sentiment", "confidence", "relevance"]
        ] = None,
        sort_type: Optional[Literal["asc", "desc"]] = None,
        continent: Optional[
            Literal[
                "Africa",
                "Asia",
                "Europe",
                "Middle East",
                "North America",
                "South America",
                "Oceania",
            ]
        ] = None,
        offset: Optional[Union[int, str]] = None,
        limit: int = 50,
        expand_updates: bool = False,
        max_updates: int = 11,
        max_articles: int = 5,
        reddit: int = 0,
        method: Literal["nl", "kw", "both"] = "kw",
        obj_type: Optional[List[Literal["story", "story_update"]]] = None,
        provocative: Literal["unknown", "low", "medium", "high", "all"] = "all",
        citation_method: Literal["brackets", "urls", "none"] = "brackets",
        strategy: Literal[
            "default", "topstories", "topstories_continents", "topstories_categories"
        ] = "default",
        *,
        http_headers: Optional[Dict] = None,
    ) -> StoriesResponse:
        """
        List and filter storylines.

        Without a `query`, lists the storylines the world is covering, filtered by
        category, continent and time. With a `query`, searches storylines, or their
        updates with `obj_type=["story_update"]`. Each update cites the articles it was
        built from, but this is not an article search: use `news.search_news` for that.

        https://docs.asknews.app/en/reference#get-/v1/storylines

        :param query: The query. A keyword query with `method="kw"`, a natural
            language query with `method="nl"`.
        :type query: Optional[str]
        :param categories: The categories to filter on.
        :type categories: Optional[List[str]]
        :param uuids: The storyline UUIDs to retrieve.
        :type uuids: Optional[List[UUID]]
        :param start_timestamp: The start timestamp.
        :type start_timestamp: Optional[int]
        :param end_timestamp: The end timestamp.
        :type end_timestamp: Optional[int]
        :param sort_by: What to sort by.
        :type sort_by: Optional[str]
        :param sort_type: Ascending or descending order.
        :type sort_type: Optional[str]
        :param continent: The continent to filter on.
        :type continent: Optional[str]
        :param offset: The offset.
        :type offset: Optional[Union[int, str]]
        :param limit: The limit.
        :type limit: int
        :param expand_updates: Whether to expand updates.
        :type expand_updates: bool
        :param max_updates: The max updates per storyline.
        :type max_updates: int
        :param max_articles: The max articles per update.
        :type max_articles: int
        :param reddit: Amount of Reddit threads to include per update.
        :type reddit: int
        :param method: The search method: "kw" (keyword), "nl" (natural language) or
            "both".
        :type method: str
        :param obj_type: The object types to return: "story", "story_update" or both.
            Defaults to ["story"].
        :type obj_type: Optional[List[str]]
        :param provocative: The provocative level to filter on.
        :type provocative: str
        :param citation_method: The citation method.
        :type citation_method: str
        :param strategy: The search strategy.
        :type strategy: str
        :param http_headers: Additional HTTP headers.
        :type http_headers: Optional[Dict]
        :return: The storylines response.
        :rtype: StoriesResponse
        """
        response = self.client.request(
            method="GET",
            endpoint="/v1/storylines",
            query={
                "query": query,
                "categories": categories,
                "start_timestamp": start_timestamp,
                "end_timestamp": end_timestamp,
                "offset": offset,
                "method": method,
                "sort_by": sort_by,
                "sort_type": sort_type,
                "continent": continent,
                "obj_type": obj_type if obj_type is not None else ["story"],
                "reddit": reddit,
                "limit": limit,
                "expand_updates": expand_updates,
                "max_updates": max_updates,
                "max_articles": max_articles,
                "uuids": uuids,
                "provocative": provocative,
                "citation_method": citation_method,
                "strategy": strategy,
            },
            headers=http_headers,
            accept=[(StoriesResponse.__content_type__, 1.0)],
        )

        return StoriesResponse.model_validate(response.content)

    def get_storyline(
        self,
        story_id: Union[UUID, str],
        expand_updates: bool = True,
        max_updates: int = 11,
        max_articles: int = 5,
        reddit: int = 0,
        citation_method: Literal["brackets", "urls", "none"] = "brackets",
        condense_auxillary_updates: bool = False,
        *,
        http_headers: Optional[Dict] = None,
    ) -> StoryResponse:
        """
        Get one storyline with its updates and their analytics.

        https://docs.asknews.app/en/reference#get-/v1/storylines/-story_id-

        :param story_id: The storyline UUID, an update UUID, or the URL-safe title.
        :type story_id: Union[UUID, str]
        :param expand_updates: Whether to expand updates.
        :type expand_updates: bool
        :param max_updates: The max updates in the storyline.
        :type max_updates: int
        :param max_articles: The max articles per update.
        :type max_articles: int
        :param reddit: Amount of Reddit threads to include per update.
        :type reddit: int
        :param citation_method: The citation method.
        :type citation_method: Literal["brackets", "urls", "none"]
        :param condense_auxillary_updates: Whether to condense auxiliary updates.
        :type condense_auxillary_updates: bool
        :param http_headers: Additional HTTP headers.
        :type http_headers: Optional[Dict]
        :return: The storyline response.
        :rtype: StoryResponse
        """
        response = self.client.request(
            method="GET",
            endpoint="/v1/storylines/{story_id}",
            query={
                "expand_updates": expand_updates,
                "max_updates": max_updates,
                "max_articles": max_articles,
                "reddit": reddit,
                "citation_method": citation_method,
                "condense_auxillary_updates": condense_auxillary_updates,
            },
            params={"story_id": story_id},
            headers=http_headers,
            accept=[(StoryResponse.__content_type__, 1.0)],
        )
        return StoryResponse.model_validate(response.content)


class AsyncStorylinesAPI(BaseAPI[AsyncAPIClient]):
    """
    Storylines API

    A storyline clusters multi-source coverage of one development and tracks it over
    time as a log of updates, each with its own coverage, sentiment and entity
    analytics. To find articles about a query, use `news.search_news` instead.

    https://docs.asknews.app/en/reference#tag--storylines
    """

    async def search_storylines(
        self,
        query: Optional[str] = None,
        categories: Optional[
            List[
                Literal[
                    "Politics",
                    "Economy",
                    "Finance",
                    "Science",
                    "Technology",
                    "Sports",
                    "Climate",
                    "Environment",
                    "Culture",
                    "Entertainment",
                    "Business",
                    "Health",
                    "International",
                ]
            ]
        ] = None,
        uuids: Optional[List[UUID]] = None,
        start_timestamp: Optional[int] = None,
        end_timestamp: Optional[int] = None,
        sort_by: Optional[
            Literal["published", "coverage", "sentiment", "confidence", "relevance"]
        ] = None,
        sort_type: Optional[Literal["asc", "desc"]] = None,
        continent: Optional[
            Literal[
                "Africa",
                "Asia",
                "Europe",
                "Middle East",
                "North America",
                "South America",
                "Oceania",
            ]
        ] = None,
        offset: Optional[Union[int, str]] = None,
        limit: int = 50,
        expand_updates: bool = False,
        max_updates: int = 11,
        max_articles: int = 5,
        reddit: int = 0,
        method: Literal["nl", "kw", "both"] = "kw",
        obj_type: Optional[List[Literal["story", "story_update"]]] = None,
        provocative: Literal["unknown", "low", "medium", "high", "all"] = "all",
        citation_method: Literal["brackets", "urls", "none"] = "brackets",
        strategy: Literal[
            "default", "topstories", "topstories_continents", "topstories_categories"
        ] = "default",
        *,
        http_headers: Optional[Dict] = None,
    ) -> StoriesResponse:
        """
        List and filter storylines.

        Without a `query`, lists the storylines the world is covering, filtered by
        category, continent and time. With a `query`, searches storylines, or their
        updates with `obj_type=["story_update"]`. Each update cites the articles it was
        built from, but this is not an article search: use `news.search_news` for that.

        https://docs.asknews.app/en/reference#get-/v1/storylines

        :param query: The query. A keyword query with `method="kw"`, a natural
            language query with `method="nl"`.
        :type query: Optional[str]
        :param categories: The categories to filter on.
        :type categories: Optional[List[str]]
        :param uuids: The storyline UUIDs to retrieve.
        :type uuids: Optional[List[UUID]]
        :param start_timestamp: The start timestamp.
        :type start_timestamp: Optional[int]
        :param end_timestamp: The end timestamp.
        :type end_timestamp: Optional[int]
        :param sort_by: What to sort by.
        :type sort_by: Optional[str]
        :param sort_type: Ascending or descending order.
        :type sort_type: Optional[str]
        :param continent: The continent to filter on.
        :type continent: Optional[str]
        :param offset: The offset.
        :type offset: Optional[Union[int, str]]
        :param limit: The limit.
        :type limit: int
        :param expand_updates: Whether to expand updates.
        :type expand_updates: bool
        :param max_updates: The max updates per storyline.
        :type max_updates: int
        :param max_articles: The max articles per update.
        :type max_articles: int
        :param reddit: Amount of Reddit threads to include per update.
        :type reddit: int
        :param method: The search method: "kw" (keyword), "nl" (natural language) or
            "both".
        :type method: str
        :param obj_type: The object types to return: "story", "story_update" or both.
            Defaults to ["story"].
        :type obj_type: Optional[List[str]]
        :param provocative: The provocative level to filter on.
        :type provocative: str
        :param citation_method: The citation method.
        :type citation_method: str
        :param strategy: The search strategy.
        :type strategy: str
        :param http_headers: Additional HTTP headers.
        :type http_headers: Optional[Dict]
        :return: The storylines response.
        :rtype: StoriesResponse
        """
        response = await self.client.request(
            method="GET",
            endpoint="/v1/storylines",
            query={
                "query": query,
                "categories": categories,
                "start_timestamp": start_timestamp,
                "end_timestamp": end_timestamp,
                "offset": offset,
                "method": method,
                "sort_by": sort_by,
                "sort_type": sort_type,
                "continent": continent,
                "obj_type": obj_type if obj_type is not None else ["story"],
                "reddit": reddit,
                "limit": limit,
                "expand_updates": expand_updates,
                "max_updates": max_updates,
                "max_articles": max_articles,
                "uuids": uuids,
                "provocative": provocative,
                "citation_method": citation_method,
                "strategy": strategy,
            },
            headers=http_headers,
            accept=[(StoriesResponse.__content_type__, 1.0)],
        )

        return StoriesResponse.model_validate(response.content)

    async def get_storyline(
        self,
        story_id: Union[UUID, str],
        expand_updates: bool = True,
        max_updates: int = 11,
        max_articles: int = 5,
        reddit: int = 0,
        citation_method: Literal["brackets", "urls", "none"] = "brackets",
        condense_auxillary_updates: bool = False,
        *,
        http_headers: Optional[Dict] = None,
    ) -> StoryResponse:
        """
        Get one storyline with its updates and their analytics.

        https://docs.asknews.app/en/reference#get-/v1/storylines/-story_id-

        :param story_id: The storyline UUID, an update UUID, or the URL-safe title.
        :type story_id: Union[UUID, str]
        :param expand_updates: Whether to expand updates.
        :type expand_updates: bool
        :param max_updates: The max updates in the storyline.
        :type max_updates: int
        :param max_articles: The max articles per update.
        :type max_articles: int
        :param reddit: Amount of Reddit threads to include per update.
        :type reddit: int
        :param citation_method: The citation method.
        :type citation_method: Literal["brackets", "urls", "none"]
        :param condense_auxillary_updates: Whether to condense auxiliary updates.
        :type condense_auxillary_updates: bool
        :param http_headers: Additional HTTP headers.
        :type http_headers: Optional[Dict]
        :return: The storyline response.
        :rtype: StoryResponse
        """
        response = await self.client.request(
            method="GET",
            endpoint="/v1/storylines/{story_id}",
            query={
                "expand_updates": expand_updates,
                "max_updates": max_updates,
                "max_articles": max_articles,
                "reddit": reddit,
                "citation_method": citation_method,
                "condense_auxillary_updates": condense_auxillary_updates,
            },
            params={"story_id": story_id},
            headers=http_headers,
            accept=[(StoryResponse.__content_type__, 1.0)],
        )
        return StoryResponse.model_validate(response.content)
