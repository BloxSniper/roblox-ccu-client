"""Core client — async HTTP calls to the public Roblox Games API."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Sequence

import httpx

GAMES_API = "https://games.roblox.com/v1/games"
BATCH_LIMIT = 100


@dataclass(frozen=True, slots=True)
class GameInfo:
    universe_id: int
    name: str
    creator_name: str | None
    genre: str | None
    playing: int
    visits: int
    favorites: int


async def get_ccu(universe_id: int, *, client: httpx.AsyncClient | None = None) -> int:
    result = await get_ccu_batch([universe_id], client=client)
    return result.get(universe_id, 0)


async def get_ccu_batch(
    universe_ids: Sequence[int],
    *,
    client: httpx.AsyncClient | None = None,
) -> dict[int, int]:
    if not universe_ids:
        return {}

    own_client = client is None
    if own_client:
        client = httpx.AsyncClient(timeout=15)

    try:
        results: dict[int, int] = {}
        chunks = [
            universe_ids[i : i + BATCH_LIMIT]
            for i in range(0, len(universe_ids), BATCH_LIMIT)
        ]

        async def fetch_chunk(ids: Sequence[int]) -> None:
            ids_str = ",".join(str(i) for i in ids)
            resp = await client.get(GAMES_API, params={"universeIds": ids_str})  # type: ignore[union-attr]
            resp.raise_for_status()
            for game in resp.json().get("data", []):
                uid = game.get("id")
                playing = game.get("playing", 0)
                if uid is not None:
                    results[uid] = playing

        await asyncio.gather(*(fetch_chunk(chunk) for chunk in chunks))
        return results
    finally:
        if own_client:
            await client.aclose()  # type: ignore[union-attr]


async def get_game_info(
    universe_id: int,
    *,
    client: httpx.AsyncClient | None = None,
) -> GameInfo | None:
    own_client = client is None
    if own_client:
        client = httpx.AsyncClient(timeout=15)

    try:
        resp = await client.get(GAMES_API, params={"universeIds": str(universe_id)})  # type: ignore[union-attr]
        resp.raise_for_status()
        data = resp.json().get("data", [])
        if not data:
            return None
        g = data[0]
        return GameInfo(
            universe_id=g["id"],
            name=g.get("name", ""),
            creator_name=g.get("creator", {}).get("name"),
            genre=g.get("genre"),
            playing=g.get("playing", 0),
            visits=g.get("visits", 0),
            favorites=g.get("favoritedCount", 0),
        )
    finally:
        if own_client:
            await client.aclose()  # type: ignore[union-attr]
