import asyncio, logging
from dataclasses import dataclass
from .transport import DiscordMessage
log = logging.getLogger(__name__)

@dataclass
class Pending:
    request_id: str
    outbound_id: str | None
    channel_id: str
    marker: str
    future: asyncio.Future

class ResponseMatcher:
    """Strict matching: expected author, channel, then reply reference or own marker."""
    def __init__(self, agent_user_id: str): self.pending={}; self.agent_user_id=str(agent_user_id)
    def add(self, pending): self.pending[pending.request_id] = pending
    def set_outbound_id(self, request_id, message_id):
        if request_id in self.pending: self.pending[request_id].outbound_id=str(message_id)
    def remove(self, request_id): self.pending.pop(request_id, None)
    def fail_all(self, error):
        for p in self.pending.values():
            if not p.future.done(): p.future.set_exception(error)
        self.pending.clear()
    async def consider(self, message):
        log.info('AGENT_MESSAGE_RECEIVED', extra={'message_id':message.id,'channel_id':message.channel_id,'author_id':message.author_id,'reference_id':message.reference_id})
        for rid, p in list(self.pending.items()):
            accepted = message.author_id == self.agent_user_id and message.channel_id == p.channel_id
            method = None
            if accepted and p.outbound_id and message.reference_id == p.outbound_id: method='reply_reference'
            elif accepted and message.content and p.marker in message.content: method='marker'
            if method:
                self.pending.pop(rid)
                if not p.future.done(): p.future.set_result(message.content)
                log.info('CORRELATION_ACCEPTED', extra={'request_id':rid,'method':method,'message_id':message.id})
                return rid
            log.info('CORRELATION_REJECTED', extra={'request_id':rid,'message_id':message.id})
        return None
