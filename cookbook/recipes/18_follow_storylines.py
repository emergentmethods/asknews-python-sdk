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
#   the headline, `key_takeaways`, `contradictions` and up to two cited
#   articles.
#   `get_storyline` returns the updates in full, with `new_information`, the
#   entities and the coverage shares.
# - The list returns at most 10 storylines per page, 2 updates per
#   storyline and 15 articles per update; `get_storyline` at most 10 updates
#   and 25 articles per update. A larger value is reduced to the maximum
#   without an error.
# - Keep a storyline's `uuid` and the updates you have processed, and come
#   back for the new ones (see the last section).
# - Storylines need the Spelunker, Analyst or Enterprise plan. A list or
#   search costs 10 credits, one storyline 1 credit. Responses may be cached
#   for up to 60 seconds, so the same request within a minute can return the
#   same storylines.
#
# `ask.stories.search_stories()` and `ask.stories.get_story()` call the
# deprecated `/v1/stories` routes and raise a `DeprecationWarning`. In the
# `storylines` methods, `continent` takes a list.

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
    continent=["North America"],
    expand_updates=True,
    max_updates=1,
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
# the next page. Stop when a page has no storylines or no `offset`, and cap
# the number of pages. With `method="nl"`, request one page only: the offset
# is not applied.

# %%
page = response
for _ in range(4):
    if not page.stories or page.offset is None:
        break
    page = ask.storylines.search_storylines(**list_params, offset=page.offset)
    print([storyline.uuid for storyline in page.stories])

# %% [markdown]
# ## One storyline per region or category
#
# `strategy` picks the most widely covered storyline in each group, measured
# by the number of distinct outlets. `"topstories_categories"` returns one
# per category group, `"topstories_continents"` one per region. These
# strategies ignore `categories` and `continent` and return a single page.
# With a `query`, `"topstories"` is refused and the other two are ignored.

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
# `"both"`. `similarity_score_threshold` (default `0.75`) drops weaker
# matches; lower it when a query finds nothing. `obj_type=["story_update"]`
# matches every update instead of each storyline's latest one, and returns
# each matching update inside its storyline, with `requested_update_uuid` set
# to it.

# %%
response = ask.storylines.search_storylines(
    query="semiconductor export controls",
    method="kw",
    expand_updates=True,
    max_updates=1,
)
if not response.stories:
    print("No storyline matches. Broaden the query, or lower similarity_score_threshold.")
for storyline in response.stories:
    print(storyline.uuid, storyline.updates[0].headline)

# %% [markdown]
# ## Read one storyline in full
#
# `get_storyline` takes the storyline's `uuid` and returns its latest updates
# in full, newest first.

# %%
if not response.stories:
    raise SystemExit("No storyline to read: the search above found none.")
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
# ## Read the updates around one update
#
# Given an update's UUID or `url_safe_title` instead, `get_storyline`
# returns `max_updates` consecutive updates around that update, newest
# first, not the latest ones. Find the update you asked for by matching its
# UUID against `requested_update_uuid`.

# %%
older_update = storyline.updates[-1]

window = ask.storylines.get_storyline(story_id=older_update.url_safe_title, max_updates=3)
requested = next(u for u in window.updates if str(u.uuid) == window.requested_update_uuid)
print(requested.headline)
print("Updates in the window:", [u.headline for u in window.updates])

# %% [markdown]
# ## Coverage and sentiment over time
#
# The storyline carries one entry per update in each series, oldest first:
# `n_articles` (each update's article count), `sentiment`,
# `sentiment_timestamps` (when each update was made), and
# `rolling_sentiment` (the sum of `sentiment` over a window of recent
# updates). They cover every update, not only the ones the request returned,
# so you can see whether a storyline is gaining or losing coverage and
# whether its tone is shifting. `sentiment_timestamps` and
# `rolling_sentiment` can be empty.

# %%
timestamps = storyline.sentiment_timestamps or [None] * len(storyline.sentiment)
for ts, n_articles, sentiment in zip(timestamps, storyline.n_articles, storyline.sentiment):
    print(ts, n_articles, sentiment)

if storyline.rolling_sentiment:
    print("Rolling sentiment:", storyline.rolling_sentiment)
else:
    print("No rolling sentiment for this storyline.")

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
