from bridge.diagnostics import event_report, correlation_report
from bridge.discord.transport import DiscordMessage
def test_metadata_and_secret_safe():
 m=DiscordMessage('1','c','a','secret-token',1,'o','t',True,'Agent','g',2,3,4)
 out=event_report(m,'marker')
 assert 'message_id: 1' in out and 'thread_id: t' in out and 'author_is_bot: true' in out
 assert 'secret-token' not in out
def test_analysis_is_pure_and_rejects():
 m=DiscordMessage('1','c','other','x',1)
 out=correlation_report(m,'agent','c','o','marker')
 assert 'agent identity: FAIL' in out and 'REJECT / AMBIGUOUS' in out
def test_malformed_optional_fields():
 assert '=== DISCORD EVENT ===' in event_report(DiscordMessage('','','','',0))
