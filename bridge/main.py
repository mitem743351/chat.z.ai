import asyncio, logging
import uvicorn
from .config import Settings
from .discord.client import DiscordClient
from .discord.adapter import DiscordAdapter
from .api import create_app
async def run(settings):
    logging.basicConfig(level=settings.log_level, format='%(asctime)s %(levelname)s %(name)s %(message)s')
    transport=DiscordClient(settings.discord_token,settings.guild_id,settings.channel_id)
    adapter=DiscordAdapter(transport,settings.channel_id,settings.agent_user_id,settings.timeout)
    app=create_app(settings,adapter,transport)
    discord_task=asyncio.create_task(transport.start())
    server=uvicorn.Server(uvicorn.Config(app,host=settings.host,port=settings.port,log_level=settings.log_level.lower()))
    try: await server.serve()
    finally: await transport.close(); discord_task.cancel()
def main():
    try: settings=Settings.from_env()
    except Exception as e: raise SystemExit(str(e))
    asyncio.run(run(settings))
if __name__=='__main__': main()
