import asyncio, time, uuid, logging
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from .discord.adapter import DiscordAdapter, AgentTimeout
log=logging.getLogger(__name__)
class Message(BaseModel): role: str; content: str
class CompletionRequest(BaseModel):
    model: str; messages: list[Message]; temperature: float|None=None; max_tokens: int|None=None
    class Config: extra='forbid'
def create_app(settings, adapter, transport):
    app=FastAPI(title='Z.ai Discord Bridge', version='0.1.0'); semaphore=asyncio.Semaphore(settings.max_concurrent)
    @app.get('/v1/models')
    async def models(authorization: str|None=Header(None)):
        auth(authorization,settings.local_api_key)
        return {'object':'list','data':[{'id':settings.model,'object':'model','owned_by':'zai-discord-bridge'}]}
    @app.post('/v1/chat/completions')
    async def completions(body: CompletionRequest, authorization: str|None=Header(None)):
        auth(authorization,settings.local_api_key)
        if not body.messages: raise HTTPException(400,'messages must not be empty')
        if body.model != settings.model: raise HTTPException(400,f'unsupported model: {body.model}')
        request_id=uuid.uuid4().hex; prompt='\n'.join(f'{m.role}: {m.content}' for m in body.messages)
        log.info('request accepted',extra={'request_id':request_id})
        try:
            async with semaphore: answer=await adapter.ask(request_id,prompt)
        except AgentTimeout as e: raise HTTPException(504,str(e))
        except (ConnectionError, RuntimeError) as e: raise HTTPException(503,str(e))
        except Exception: log.exception('request failed',extra={'request_id':request_id}); raise HTTPException(500,'internal bridge error')
        return {'id':f'chatcmpl-{request_id}','object':'chat.completion','created':int(time.time()),'model':body.model,'choices':[{'index':0,'message':{'role':'assistant','content':answer},'finish_reason':'stop'}],'usage':{'prompt_tokens':0,'completion_tokens':0,'total_tokens':0}}
    return app
def auth(value,key):
    if value != f'Bearer {key}': raise HTTPException(401,'invalid or missing API key',headers={'WWW-Authenticate':'Bearer'})
