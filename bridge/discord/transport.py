from dataclasses import dataclass
from typing import Protocol, Awaitable, Callable

@dataclass(frozen=True)
class DiscordMessage:
    id: str
    channel_id: str
    author_id: str
    content: str
    timestamp: float
    reference_id: str | None = None
    thread_id: str | None = None
    is_bot: bool = True

class DiscordTransport(Protocol):
    bot_user_id: str
    async def send(self, channel_id: int, content: str) -> DiscordMessage: ...
    def subscribe(self, callback: Callable[[DiscordMessage], Awaitable[None]]) -> None: ...
    async def start(self) -> None: ...
    async def close(self) -> None: ...
    def healthy(self) -> bool: ...
