"""Registro en memoria de cancelacion cooperativa (respaldado por Pub/Sub en produccion)."""

from __future__ import annotations

import asyncio


class CancelRegistry:
    def __init__(self) -> None:
        self._events: dict[str, asyncio.Event] = {}

    def register(self, run_id: str) -> asyncio.Event:
        ev = asyncio.Event()
        self._events[run_id] = ev
        return ev

    def cancel(self, run_id: str) -> bool:
        ev = self._events.get(run_id)
        if ev is None:
            return False
        ev.set()
        return True

    def cleanup(self, run_id: str) -> None:
        self._events.pop(run_id, None)


cancel_registry = CancelRegistry()
