from dataclasses import dataclass
import os

class ConfigError(ValueError): pass

def _required(name: str) -> str:
    value = os.getenv(name, '').strip()
    if not value: raise ConfigError(f'{name} is required')
    return value

@dataclass(frozen=True)
class Settings:
    discord_token: str
    guild_id: int
    channel_id: int
    agent_user_id: str
    local_api_key: str
    host: str = '127.0.0.1'
    port: int = 8000
    timeout: float = 120.0
    log_level: str = 'INFO'
    model: str = 'zai-agent'
    max_concurrent: int = 4

    @classmethod
    def from_env(cls):
        try:
            return cls(_required('DISCORD_BOT_TOKEN'), int(_required('DISCORD_GUILD_ID')),
                int(_required('DISCORD_CHANNEL_ID')), _required('ZAI_AGENT_USER_ID'), _required('LOCAL_API_KEY'),
                os.getenv('LOCAL_HOST','127.0.0.1'), int(os.getenv('LOCAL_PORT','8000')),
                float(os.getenv('REQUEST_TIMEOUT','120')), os.getenv('LOG_LEVEL','INFO'),
                os.getenv('EXPOSED_MODEL','zai-agent'), int(os.getenv('MAX_CONCURRENT_REQUESTS','4')))
        except (ValueError, TypeError) as e: raise ConfigError(f'invalid configuration: {e}') from e
