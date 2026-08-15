import asyncio
from bridge.discord.matcher import ResponseMatcher, Pending
from bridge.discord.transport import DiscordMessage
async def test_reply_correlation():
    m=ResponseMatcher(); f=asyncio.get_running_loop().create_future()
    m.add(Pending('r','out','42','[[bridge:r]]',f))
    await m.consider(DiscordMessage('in','42','agent','answer',1,'out',None,True))
    assert await f == 'answer'
async def test_unrelated_not_matched():
    m=ResponseMatcher(); f=asyncio.get_running_loop().create_future()
    m.add(Pending('r','out','42','[[bridge:r]]',f))
    assert await m.consider(DiscordMessage('x','42','agent','unrelated',1,None,None,True)) is None
    assert not f.done()
