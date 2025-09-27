
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config =  SettingsConfigDict(env_file='services/candles/settings.env',env_file_encoding='utf-8')

    kafka_broker_address: str ## These are passed an env. variables. Or load them from a file
    kafka_input_topic: str
    kafka_output_topic:str
    candle_sec:int

config = Settings()
