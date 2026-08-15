import asyncio, uuid, logging
from .matcher import ResponseMatcher, Pending
log=logging.getLogger(__name__)
class AgentTimeout(TimeoutError): pass
class DiscordAdapter:
    def __init__(self, transport, channel_id, timeout=120):
        self.transport=transport; self.channel_id=channel_id; self.timeout=timeout; self.matcher=ResponseMatcher(); transport.subscribe(self._on_message)
    async def _on_message(self, message): await self.matcher.consider(message)
    async def ask(self, request_id, text):
        marker=f'[[bridge:{request_id}]]'
        outbound=await self.transport.send(self.channel_id, f'{marker}\n{text}')
        loop=asyncio.get_running_loop(); future=loop.create_future()
        self.matcher.add(Pending(request_id,str(outbound.id),str(self.channel_id),marker,future))
        try: return await asyncio.wait_for(future,self.timeout)
        except asyncio.TimeoutError as e: self.matcher.remove(request_id); raise AgentTimeout(f'no matched Agent response within {self.timeout}s') from e
