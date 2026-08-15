import asyncio, re
from dataclasses import dataclass
from .transport import DiscordMessage

@dataclass
class Pending:
    request_id: str
    outbound_id: str
    channel_id: str
    marker: str
    future: asyncio.Future

class ResponseMatcher:
    """Correlation order: reply-to outbound message, then explicit marker, never arrival alone."""
    def __init__(self): self.pending: dict[str, Pending]={}
    def add(self, p): self.pending[p.request_id]=p
    def remove(self, request_id): self.pending.pop(request_id, None)
    async def consider(self, message: DiscordMessage):
        if not message.is_bot: return
        for request_id, p in list(self.pending.items()):
            if message.channel_id != p.channel_id: continue
            if message.reference_id == p.outbound_id or p.marker in message.content:
                self.pending.pop(request_id, None)
                if not p.future.done(): p.future.set_result(message.content)
                return request_id
        return None
