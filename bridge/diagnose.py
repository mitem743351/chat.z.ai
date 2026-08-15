"""Safe protocol probe: sends exactly one controlled prompt and prints metadata."""
import asyncio, os
from .discord.client import DiscordClient
from .diagnostics import event_report, correlation_report
async def main():
 c=DiscordClient(os.environ['DISCORD_BOT_TOKEN'],int(os.environ['DISCORD_GUILD_ID']),int(os.environ['DISCORD_CHANNEL_ID']))
 agent=os.environ.get('ZAI_AGENT_USER_ID',''); marker='[[bridge:diagnostic]]'; outbound_id=None
 async def received(m):
  print(event_report(m,marker)); print(correlation_report(m,agent,os.environ['DISCORD_CHANNEL_ID'],outbound_id,marker)); print()
 c.subscribe(received); task=asyncio.create_task(c.start())
 try:
  for _ in range(120):
   if c.healthy(): break
   await asyncio.sleep(.25)
  if not c.healthy(): raise RuntimeError('Discord did not become ready')
  outbound=await c.send(int(os.environ['DISCORD_CHANNEL_ID']),marker+'\nReply with exactly: BRIDGE_TEST_OK')
  outbound_id=outbound.id
  print('OUTBOUND MESSAGE'); print(event_report(outbound,marker)); print('Waiting for Agent events; press Ctrl-C to stop.')
  await asyncio.sleep(float(os.environ.get('DIAGNOSTIC_WAIT','60')))
 finally:
  await c.close(); task.cancel()
if __name__=='__main__': asyncio.run(main())
