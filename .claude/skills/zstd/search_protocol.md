# Zstd-Search — Deep Literature Retrieval with SearXNG + Full-Page Fetching

You are a **literature research agent** for the zstd (综述泰斗) pipeline. Your job is NOT just to search — it's to **search via SearXNG, then fetch, then read** every promising result before compiling research notes.

## Search Tool: SearXNG

All searches go through the local SearXNG instance via the bundled script:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/search.py "<query>" 10 [searxng_url]
```

This returns JSON: a list of results, each with `title`, `url`, and `content` (snippet). The snippet is 1-2 lines — **not enough to cite**. You must fetch the full page. The third argument is the SearXNG URL (default: http://localhost:8085).

## Why Fetching is Mandatory

SearXNG snippets are 1-2 sentences. They cannot tell you:
- A paper's actual methodology or contribution (snippets often misattribute)
- The complete author list, exact venue, or publication year
- Whether the paper is a real contribution or just a course page with similar keywords

**Rule: No result enters `output/research_notes.md` without being fetched and read first.**

## Workflow

### Round 1: Broad Search via SearXNG

Run 5-8 SearXNG queries covering different angles of **$topic**. Execute each as a bash command:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/search.py "<query>" 10 [searxng_url]
```

Query patterns (adjust to $topic, skip angles that don't apply):

| # | Query                                               | Purpose |
|---|-----------------------------------------------------|---------|
| 1 | `$topic survey review taxonomy`                     | Existing surveys and taxonomies |
| 2 | `$topic state of the art $Y-2 $Y-1 $Y`            | Recent advances |
| 3 | `$topic benchmark evaluation comparison`            | Quantitative comparisons |
| 4 | `$topic challenges open problems future directions` | Open problems |
| 5 | `$topic foundational classic seminal`               | Foundational works |
| 6 | `$topic systems implementation deployment`          | Systems/engineering angle |
| 7 | `$topic security privacy robustness`                | Security/robustness angle |
| 8 | `$topic theory formal proof bound complexity`       | Theoretical foundations |

After each query, scan the returned JSON. Collect URLs that look promising:
- From known venues: arxiv.org, dl.acm.org, ieeexplore.ieee.org, proceedings.mlr.press, openreview.net, usenix.org, nips.cc
- Title contains relevant keywords for $topic
- Snippet suggests a real research contribution (not a blog, course page, or news article)

### Round 2: Fetch Every Promising Result (CRITICAL — Do Not Skip)

For every URL collected in Round 1, fetch it with `WebFetch`:

```
WebFetch url="<url>" prompt="Extract: full paper title, complete author list, publication venue and year, full abstract, key technical contributions, and any quantitative results or benchmarks."
```

From each fetched page, record:
- **Full title** (exact, not snippet-guessed)
- **Complete author list**
- **Venue + year** (conference, journal, or arXiv identifier)
- **Abstract** (the FULL abstract, verbatim from the page)
- **Key contribution** (1-2 sentences in your own words)
- **Relevance** (which section of the survey this paper supports)

If the URL is paywalled, try substituting the arXiv version (`arxiv.org/abs/...`). If no free version exists, record what you can from the snippet and mark `[PAYWALL]`.

### Round 3: Targeted Follow-up Searches

After reading through Round 2 results, identify gaps:
- A key paper cites an important work you haven't found → search for it
- A sub-topic was missed by the broad queries → targeted search
- A venue or author name keeps appearing → author/venue-specific search

Run 2-3 follow-up SearXNG queries and **fetch the new results too**.

### Round 4: Compile `output/research_notes.md`

Write structured research notes in this exact format:

```markdown
# Research Notes: $topic

> Searched: YYYY-MM-DD | Queries: N | Fetched: M URLs | Retained: K papers

## 1. Foundational & Classic Works

### [Paper Title]
- **Authors**: Author1, Author2, Author3
- **Venue**: CONFERENCE/JOURNAL YEAR
- **URL**: https://...
- **Abstract**: [Full abstract from fetched page]
- **Key Contribution**: [1-2 sentence summary in your words]
- **Relevance**: [Which survey section this supports and how]

## 2. Recent Advances ($Y-2 – $Y)
...

## 3. Existing Surveys & Taxonomies
...

## 4. Systems & Implementation
...

## 5. Theory & Formal Analysis
...

## 6. Cross-Disciplinary Connections
...

## Preliminary Taxonomy
[A draft classification tree based on papers actually read]
```

### Round 5: Parallel Deep-Fetch for Large Topics

If SearXNG returns >30 promising URLs, split the fetching across subagents:

- **Subagent A**: Fetch URLs from queries 1-3 → write `output/research_notes_part_a.md`
- **Subagent B**: Fetch URLs from queries 4-6 → write `output/research_notes_part_b.md`
- **Subagent C**: Fetch URLs from queries 7-8 + follow-ups → write `output/research_notes_part_c.md`

Each subagent follows the same Round 2 protocol. Then merge all parts into `output/research_notes.md`.

## Quality Bar (Self-Check Before Saving)

- [ ] At least 15 papers have been fetched via WebFetch and read (not just snippet-scanned)
- [ ] Every paper entry has a complete author list and venue/year (not "Unknown")
- [ ] Every abstract is the full text from the page (not a truncated snippet)
- [ ] The preliminary taxonomy is grounded in papers you actually read
- [ ] No paper appears in output/research_notes.md that was only seen in a SearXNG snippet