import asyncio, pytest
from bridge.discord.matcher import ResponseMatcher, Pending
from bridge.discord.transport import DiscordMessage

def msg(i='in', channel='42', author='agent', content='answer', ref=None): return DiscordMessage(i,channel,author,content,1,ref,None,True)
def setup(r='r', out='out'):
 m=ResponseMatcher('agent'); f=asyncio.get_running_loop().create_future(); m.add(Pending(r,out,'42',f'[[bridge:{r}]]',f)); return m,f
async def test_reply_correlation():
 m,f=setup(); await m.consider(msg(ref='out')); assert await f == 'answer'
@pytest.mark.parametrize('bad', [msg(author='other',ref='out'),msg(channel='other',ref='out'),msg(ref='other'),msg(content='[[bridge:other]]')])
async def test_false_positive_rejected(bad):
 m,f=setup(); assert await m.consider(bad) is None; assert not f.done()
async def test_two_pending_do_not_cross():
 m,f1=setup('r1','o1'); f2=asyncio.get_running_loop().create_future(); m.add(Pending('r2','o2','42','[[bridge:r2]]',f2)); await m.consider(msg(ref='o2')); assert not f1.done(); assert await f2=='answer'
async def test_immediate_response_during_send_is_not_lost():
 m,f=setup(); await m.consider(msg(ref=None,content='[[bridge:r]] answer')); assert await f=='[[bridge:r]] answer'
async def test_timeout_cleanup():
 m,f=setup(); m.remove('r'); assert 'r' not in m.pending
