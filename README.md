# roblox-ccu-client

Lightweight Python client for fetching live concurrent user (CCU) counts from Roblox universe IDs. Used internally by [BloxSniper](https://bloxsniper.cc) for real-time game analytics.

## Install

```bash
pip install roblox-ccu-client
```

## Quick start

```python
from bloxsniper_ccu import get_ccu, get_ccu_batch

# Single game
ccu = await get_ccu(1686885941)
print(f"Adopt Me: {ccu:,} players")

# Batch (up to 100 IDs per call)
results = await get_ccu_batch([1686885941, 383310974, 994732206])
for uid, count in results.items():
    print(f"{uid}: {count:,}")
```

## API

### `async get_ccu(universe_id: int) -> int`

Returns the current CCU for a single universe ID.

### `async get_ccu_batch(universe_ids: list[int]) -> dict[int, int]`

Returns a dict mapping universe IDs to their current CCU. Batches into chunks of 100 per the Roblox API limit.

### `async get_game_info(universe_id: int) -> GameInfo`

Returns game metadata: name, creator, genre, playing count, visits, favorites.

## Rate limits

Roblox's public API allows approximately 60 requests per minute from a single IP. This client does not implement rate limiting — bring your own if you're polling frequently.

Datacenter IPs are often blocked by Roblox. For production use, route through a residential proxy or use [RoProxy](https://roproxy.com).

## Data source

All data comes from the public Roblox API:
- `https://games.roblox.com/v1/games?universeIds=`

No authentication required. No scraping. No ToS violation.

## License

MIT

## Links

- [BloxSniper](https://bloxsniper.cc) — Real-time Roblox market intelligence
- [Roblox Games API docs](https://games.roblox.com/docs)
