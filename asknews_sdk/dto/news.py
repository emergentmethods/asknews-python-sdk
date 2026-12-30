from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field, RootModel, field_validator

from asknews_sdk.dto.base import Article, BaseSchema
from asknews_sdk.dto.stories import RedditThread


class SearchResponseDictItem(Article):
    as_string_key: Annotated[str, Field(title="As String Key")]


class NewsSearchResultItem(SearchResponseDictItem):
    """
    `paywalled` says whether the source is on the list of sources people normally pay
    to read. False means it is not on the list, not that it is free to read.
    """

    paywalled: Annotated[bool, Field(title="Paywalled")] = False


class Usage(BaseModel):
    credits: int


class SearchResponse(BaseSchema):
    as_dicts: Annotated[Optional[List[NewsSearchResultItem]], Field(None, title="As Dicts")]
    as_string: Annotated[Optional[str], Field(None, title="As String")]
    offset: Annotated[Optional[Union[int, str]], Field(None, title="Offset")]
    hit_cache: Annotated[Optional[bool], Field(None, title="Hit Cache")]
    usage: Optional[Usage] = None

    @field_validator("as_dicts", mode="before")
    @classmethod
    def _convert_search_response_dict_items(cls, value: Any) -> Any:
        if not isinstance(value, list):
            return value
        return [
            item.model_dump()
            if isinstance(item, SearchResponseDictItem)
            and not isinstance(item, NewsSearchResultItem)
            else item
            for item in value
        ]


class SourceReportItem(BaseModel):
    bson_date: Annotated[datetime, Field(title="Bson Date")]
    n_bucket: Annotated[int, Field(title="N Bucket")]
    n_selected: Annotated[int, Field(title="N Selected")]
    bucket_counts: Annotated[Dict[str, int], Field(title="Bucket Counts")]
    selected_counts: Annotated[Dict[str, int], Field(title="Selected Counts")]
    bucket_pct: Annotated[Dict[str, float], Field(title="Bucket Pct")]
    selected_pct: Annotated[Dict[str, float], Field(title="Selected Pct")]


class SourceReportResponse(BaseSchema, RootModel[List[SourceReportItem]]):
    root: Annotated[List[SourceReportItem], Field(title="SourceReportResponse")]


class ArticleResponse(BaseSchema, Article): ...


class RedditResponse(BaseSchema):
    as_dicts: Optional[List[RedditThread]] = None
    as_string: Optional[str] = None


class GraphResponse(BaseSchema):
    full_graph: Dict
    disambiguations: List[Dict]
    articles: Optional[List[SearchResponseDictItem]] = None
    query: Optional[str] = None
    docs_enhanced: Optional[List[Dict]] = None
    triples_url: Optional[str] = None
    visualize_url: Optional[str] = None


class IndexCountItem(BaseModel):
    start: datetime
    end: datetime
    count: int


class IndexCountsResponse(BaseSchema, RootModel[List[IndexCountItem]]):
    root: Annotated[List[IndexCountItem], Field(title="IndexCountsResponse")]


class ScrapeItem(BaseModel):
    user_agent: Annotated[str, Field(title="User Agent")]
    count: Annotated[int, Field(title="Count")]


class ReferralItem(BaseModel):
    site: Annotated[str, Field(title="Site")]
    count: Annotated[int, Field(title="Count")]


class ScrapeDataItem(BaseModel):
    scrapes: Annotated[List[ScrapeItem], Field(title="Scrapes")]
    referrals: Annotated[List[ReferralItem], Field(title="Referrals")]


class ScrapedURLItem(BaseModel):
    url: Annotated[str, Field(title="URL")]
    data: Annotated[Optional[ScrapeDataItem], Field(title="Data")] = None
    skip_dedupe: Annotated[bool, Field(title="Skip Dedupe check")] = False
    metadata: Annotated[Optional[Dict], Field(title="Metadata")] = None
    enrichments: Annotated[Optional[Dict], Field(title="Enrichments")] = None


class URLIndexingRequest(BaseModel):
    start_time: Annotated[datetime, Field(title="Start Time")]
    end_time: Annotated[datetime, Field(title="End Time")]
    urls: Annotated[List[ScrapedURLItem], Field(title="URLs")]


class URLIndexingResponse(BaseSchema):
    status: Annotated[str, Field(title="Status")]
    message: Annotated[Optional[str], Field(None, title="Message")]
    indexed_count: Annotated[Optional[int], Field(None, title="Indexed Count")]
