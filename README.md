# x-search-faster

`x-search-faster` is an agent skill for searching X (Twitter) through Hermes Agent's Python `tools.x_search_tool` directly.

It is designed to return source-backed X search results with:

- post URL
- visible post text
- like count
- author display name and handle
- date/time when available
- external links in the post body

This is Grok-backed X Search synthesis through Hermes, not the official X API.

## Install

Install with the Skills CLI:

```bash
npx skills add nanameru/x-search-faster --skill x-search-faster -g -a codex -y
```

For another supported agent, replace `codex` with the agent name:

```bash
npx skills add nanameru/x-search-faster --skill x-search-faster -g -a claude-code -y
```

List available skills in the repository:

```bash
npx skills add nanameru/x-search-faster --list
```

## Requirements

- `uvx`
- Hermes Agent package available through `uvx --from hermes-agent`
- Hermes/X authentication with access to Grok-backed X Search

## Direct Usage

After installation, agents should use the bundled script from the installed skill directory:

```bash
uvx --from hermes-agent python <installed-skill-dir>/scripts/run_x_search.py \
  "xAIについて最近何が話題か" --count 8
```

Print raw JSON:

```bash
uvx --from hermes-agent python <installed-skill-dir>/scripts/run_x_search.py \
  "What are people saying about xAI on X?" --raw-json
```

Generate the enriched prompt without calling Hermes:

```bash
python scripts/run_x_search.py "xAIについて最近何が話題か" --count 3 --prompt-only
```

## Notes

`x_search_tool` can take 30 seconds or longer. If returned items lack post text or source URLs, rerun with stricter wording or treat those items as incomplete.
