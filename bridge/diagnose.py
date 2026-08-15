"""Controlled one-message Discord protocol probe. Run with configured .env."""
import asyncio, os
from .discord.client import DiscordClient
async def main():
 c=DiscordClient(os.environ['DISCORD_BOT_TOKEN'],int(os.environ['DISCORD_GUILD_ID']),int(os.environ['DISCORD_CHANNEL_ID']))
 async def received(m): print({'id':m.id,'channel_id':m.channel_id,'author_id':m.author_id,'reference_id':m.reference_id,'thread_id':m.thread_id,'content_length':len(m.content)})
 c.subscribe(received)
 try:
  await c.start()
 finally: await c.close()
if __name__=='__main__': asyncio.run(main())
