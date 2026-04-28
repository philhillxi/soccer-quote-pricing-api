from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    airtable_api_key: str = ""
    airtable_base_id: str = ""
    airtable_quotes_table: str = "Quotes"
    airtable_line_items_table: str = "Quote Line Items"
    airtable_catalog_table: str = "Activity Catalog"
    airtable_outputs_table: str = "Quote Outputs"
    api_token: str = "change-me"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
