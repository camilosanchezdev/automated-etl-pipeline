from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    bcra_base_url: str = "https://api.bcra.gob.ar/estadisticas/v4.0"
    etl_variable_ids: str = "1,4,5"
    etl_cron_hour: int = 18

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def variable_ids(self) -> list[int]:
        return [int(x.strip()) for x in self.etl_variable_ids.split(",") if x.strip()]


settings = Settings()
