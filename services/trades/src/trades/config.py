
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config =  SettingsConfigDict(env_file='services/trades/src/settings.env',env_file_encoding='utf-8')

    product_id: list[str] = ['BTC/EUR']
    kafka_broker_address: str ## These are passed an env. variables. Or load them from a file
    kafka_topic_name: str

config = Settings()
