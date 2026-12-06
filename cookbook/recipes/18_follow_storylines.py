# %% [markdown]
# # Follow storylines
#
# **Use this when** you want to know what the world is covering and follow
# it as it develops: what changed in each development, where sources
# disagree, and how coverage and sentiment move across outlets, countries
# and languages.
#
# A storyline is a cluster of multi-source coverage of one development,
# tracked over time. Each time it develops, it gains an update with its own
# analytics: `new_information`, `contradictions`, `key_takeaways`, the
# outlets, countries and languages covering it, the entities involved, and
# the articles it cites. The storyline itself carries the coverage and
# sentiment series across its updates.
#
# Use something else when:
#
# | You need | Use |
# |---|---|
# | Articles, for your own code or model | `ask.news.search_news()`, see [01 Search live news](01_search_live_news.md) |
# | A notification or report on a schedule, for what you define | `ask.chat.create_alert()`, see [15 Create an alert](15_create_an_alert.md) |
# | A researched answer to a question | `ask.chat.get_deep_news()`, see [12 Run deep research (DeepNews)](12_run_deep_research.md) |
#
# Best practices:
#
# - Set `expand_updates=True` when listing or searching. Without it,
#   `updates` comes back empty.
# - Scan with the list, read with `get_storyline`. On the list,
#   `max_updates=1` returns each storyline's latest update in short form:
#   the headline, `key_takeaways`, `contradictions` and two cited articles.
#   `get_storyline` returns the updates in full, with `new_information`, the
#   entities and the coverage shares.
# - Set `limit` explicitly. The list returns at most 10 storylines per page,
#   and a larger `limit` is reduced to 10 without an error.
# - Keep a storyline's `uuid` and the updates you have processed, and come
#   back for the new ones (see the last section).
# - Storylines need the Spelunker, Analyst or Enterprise plan. A list or
#   search costs 10 credits, one storyline 1 credit. Responses are cached for
#   60 seconds, so the same request within a minute returns the same
#   storylines.
#
# `ask.stories.search_stories()` and `ask.stories.get_story()` call the
# deprecated `/v1/stories` routes. They take the same arguments as the
# `storylines` methods used here.

# %%
import os

from asknews_sdk import AskNewsSDK


ask = AskNewsSDK(
    api_key=os.environ["ASKNEWS_API_KEY"],
)

# %% [markdown]
# ## List the storylines in play
#
# Without a `query`, `search_storylines` lists the storylines with updates in
# the last 200 hours, filtered by `categories`, `continent` or how
# `provocative` the coverage is.

# %%
list_params = dict(
    categories=["Technology"],
    continent="North America",
    expand_updates=True,
    max_updates=1,
    limit=10,
)
response = ask.storylines.search_storylines(**list_params)

for storyline in response.stories:
    latest = storyline.updates[0]
    print(storyline.uuid, latest.headline)
    for point in latest.key_takeaways:
        print("  -", point)

# %% [markdown]
# ## Page through the results
#
# Pass the response's `offset` back, with otherwise identical parameters, for
# the next page. Without a query it is a cursor string; with a query it is a
# number.

# %%
if response.offset is not None:
    next_page = ask.storylines.search_storylines(**list_params, offset=response.offset)
    print([storyline.uuid for storyline in next_page.stories])

# %% [markdown]
# ## One storyline per region or category
#
# `strategy` picks the most widely covered storyline in each group, measured
# by the number of distinct outlets. `"topstories_categories"` returns one
# per category group, `"topstories_continents"` one per region. These
# strategies ignore `categories` and `continent`, return a single page, and
# cannot be combined with a `query`.

# %%
response = ask.storylines.search_storylines(
    strategy="topstories_categories",
    expand_updates=True,
    max_updates=1,
)
for storyline in response.stories:
    print(storyline.categories, storyline.updates[0].headline)

# %% [markdown]
# ## Search for a storyline
#
# With a `query`, storylines are ranked by how well they match it. `method`
# is `"kw"` (the words of the query, the default), `"nl"` (its meaning) or
# `"both"`. `obj_type=["story_update"]` matches every update instead of
# each storyline's latest one, and returns each matching update inside its
# storyline, with `requested_update_uuid` set to it.

# %%
response = ask.storylines.search_storylines(
    query="semiconductor export controls",
    method="kw",
    expand_updates=True,
    max_updates=1,
    limit=10,
)
for storyline in response.stories:
    print(storyline.uuid, storyline.updates[0].headline)

# %% [markdown]
# ## Read one storyline in full
#
# `get_storyline` takes the storyline's `uuid`, an update's UUID, or an
# update's `url_safe_title`, and returns the latest updates in full, newest
# first. It returns at most 10 updates and 25 articles per update.

# %%
storyline_id = response.stories[0].uuid

storyline = ask.storylines.get_storyline(
    story_id=storyline_id,
    max_updates=5,
    max_articles=10,
)
latest = storyline.updates[0]
print(latest.headline)
print("New:", latest.new_information)
print("Disputed:", latest.contradictions)
print("Outlets:", len(latest.sources_urls))
print("Source countries:", latest.countries_pct)
print("Languages:", latest.languages_pct)

# %% [markdown]
# ## Coverage and sentiment over time
#
# The storyline carries one entry per update in each series, oldest first:
# `sentiment_timestamps` (when the update was made), `n_articles` (its
# article count), `sentiment`, and `rolling_sentiment` (the sum of
# `sentiment` over a window of recent updates). They cover every update,
# not only the ones the request returned, so you can see whether a storyline
# is gaining or losing coverage and whether its tone is shifting.

# %%
for ts, n_articles, sentiment, rolling in zip(
    storyline.sentiment_timestamps,
    storyline.n_articles,
    storyline.sentiment,
    storyline.rolling_sentiment,
):
    print(ts, n_articles, sentiment, rolling)

# %% [markdown]
# ## Read only what changed
#
# Keep the storyline's `uuid` and the updates you have processed. On your
# next visit, fetch the storyline and keep the updates you have not seen:
# each one's `new_information` says what it adds. A request returns at most
# the 10 latest updates, so come back before more than 10 have arrived.

# %%
processed_update_uuids = set()  # load this from your own store

storyline = ask.storylines.get_storyline(story_id=storyline_id, max_updates=10)
new_updates = [u for u in storyline.updates if u.uuid not in processed_update_uuids]

for update in reversed(new_updates):  # oldest first
    print(update.story_update_ts, update.new_information)
    processed_update_uuids.add(update.uuid)
