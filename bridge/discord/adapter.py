import asyncio, logging
from .matcher import ResponseMatcher, Pending
log=logging.getLogger(__name__)
class AgentTimeout(TimeoutError): pass
class TransportUnavailable(ConnectionError): pass
class DiscordAdapter:
    def __init__(self, transport, channel_id, agent_user_id, timeout=120):
        self.transport=transport; self.channel_id=channel_id; self.timeout=timeout; self.matcher=ResponseMatcher(agent_user_id); transport.subscribe(self._on_message)
    async def _on_message(self, message): await self.matcher.consider(message)
    async def ask(self, request_id, text):
        marker=f'[[bridge:{request_id}]]'; loop=asyncio.get_running_loop(); future=loop.create_future()
        # Register before send. The outbound ID is filled in atomically after send returns.
        self.matcher.add(Pending(request_id,None,str(self.channel_id),marker,future)); log.info('PENDING_REGISTERED',extra={'request_id':request_id})
        try:
            outbound=await self.transport.send(self.channel_id, f'{marker}\n{text}')
            self.matcher.set_outbound_id(request_id,outbound.id); log.info('DISCORD_MESSAGE_SENT',extra={'request_id':request_id,'message_id':outbound.id})
            return await asyncio.wait_for(future,self.timeout)
        except asyncio.TimeoutError as e: raise AgentTimeout(f'no matched Agent response within {self.timeout}s') from e
        except Exception:
            self.matcher.remove(request_id); raise
        finally: self.matcher.remove(request_id)
    def disconnected(self, error=None): self.matcher.fail_all(TransportUnavailable(str(error or 'Discord disconnected')))
