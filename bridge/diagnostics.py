from dataclasses import dataclass
from .discord.transport import DiscordMessage

def event_report(m: DiscordMessage, marker: str|None=None) -> str:
    detected=bool(marker and marker in m.content)
    vals=[('event',m.event_type),('message_id',m.id),('guild_id',m.guild_id or ''),('channel_id',m.channel_id),('thread_id',m.thread_id or ''),('author_id',m.author_id),('author_name',m.author_name),('author_is_bot',str(m.is_bot).lower()),('reference_message_id',m.reference_id or ''),('is_reply',str(bool(m.reference_id)).lower()),('created_at',str(m.timestamp)),('edited_at',str(m.edited_timestamp or '')),('attachments',str(m.attachments)),('embeds',str(m.embeds)),('content_length',str(len(m.content))),('marker_detected',str(detected).lower())]
    return '=== DISCORD EVENT ===\n'+'\n'.join(f'{k}: {v}' for k,v in vals)+'\n====================='
def correlation_report(m, agent_id, channel_id, outbound_id=None, marker=None):
    identity=m.author_id==str(agent_id); channel=m.channel_id==str(channel_id); ref=bool(outbound_id and m.reference_id==str(outbound_id)); mark=bool(marker and marker in m.content)
    accepted=identity and channel and (ref or mark)
    return '\n'.join(['Correlation analysis:',f'  agent identity: {"PASS" if identity else "FAIL"}',f'  channel: {"PASS" if channel else "FAIL"}',f'  reply reference: {"PASS" if ref else "FAIL"}',f'  request marker: {"PASS" if mark else "FAIL"}',f'  result: {"ACCEPT" if accepted else "REJECT / AMBIGUOUS"}'])
