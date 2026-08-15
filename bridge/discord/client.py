import logging, time
from typing import Awaitable, Callable
from .transport import DiscordMessage
log=logging.getLogger(__name__)

class DiscordClient:
    def __init__(self, token: str, guild_id: int, channel_id: int):
        try:
            import discord
        except ImportError as e: raise RuntimeError('discord.py is required') from e
        self.discord=discord; self.token=token; self.guild_id=guild_id; self.channel_id=channel_id
        self.bot_user_id=''; self._callbacks: list[Callable[[DiscordMessage], Awaitable[None]]]=[]; self._ready=False
        intents=discord.Intents.default(); intents.message_content=True
        self.client=discord.Client(intents=intents)
        @self.client.event
        async def on_ready():
            self.bot_user_id=str(self.client.user.id); self._ready=True; log.info('discord connected', extra={'guild_id':guild_id,'channel_id':channel_id})
        async def emit(message, event_type):
            if message.author.id == self.client.user.id or message.channel.id != self.channel_id: return
            ref=getattr(getattr(message,'reference',None),'message_id',None)
            item=DiscordMessage(str(message.id),str(message.channel.id),str(message.author.id),message.content,message.created_at.timestamp(),str(ref) if ref else None,str(getattr(message.channel,'id',None)),getattr(message.author,'bot',False),str(message.author),str(getattr(message.guild,'id',None)) if message.guild else None,getattr(message,'edited_at',None).timestamp() if getattr(message,'edited_at',None) else None,len(message.attachments),len(message.embeds),event_type)
            for callback in self._callbacks: await callback(item)
        @self.client.event
        async def on_message(message): await emit(message, 'message_create')
        @self.client.event
        async def on_message_edit(before, after): await emit(after, 'message_edit')
    def subscribe(self, callback): self._callbacks.append(callback)
    async def send(self, channel_id, content):
        channel=self.client.get_channel(channel_id)
        if channel is None: raise ConnectionError('configured Discord channel is unavailable')
        msg=await channel.send(content)
        return DiscordMessage(str(msg.id),str(channel_id),self.bot_user_id,msg.content,time.time(),None,None,True)
    async def start(self): await self.client.start(self.token)
    async def close(self): await self.client.close(); self._ready=False
    def healthy(self): return self._ready and not self.client.is_closed()
