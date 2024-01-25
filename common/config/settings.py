from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class CookieCheckerSettings(BaseSettings):
    valid_dir: str
    invalid_dir: str

    model_config = SettingsConfigDict(env_prefix="CHECKER_", env_file=".env")


class SeleniumDriverSettings(BaseSettings):
    binary_location: str

    model_config = SettingsConfigDict(env_prefix="DRIVER_", env_file=".env")


class ProxySettings(BaseSettings):
    host: Optional[str]
    port: Optional[str]
    username: Optional[str]
    password: Optional[str]
    updating_link: Optional[str]

    model_config = SettingsConfigDict(env_prefix="PROXY_", env_file=".env")


class EmailSettings(BaseSettings):
    imap_host: str

    model_config = SettingsConfigDict(env_prefix="EMAIL_", env_file=".env")


class GitHubSettings(BaseSettings):
    json_accounts_dir: str
    netscape_accounts_dir: str

    model_config = SettingsConfigDict(env_prefix="GITHUB_", env_file=".env")


class Settings(BaseSettings):
    checker: CookieCheckerSettings = CookieCheckerSettings()
    driver: SeleniumDriverSettings = SeleniumDriverSettings()
    proxy: ProxySettings = ProxySettings()
    email: EmailSettings = EmailSettings()
    github: GitHubSettings = GitHubSettings()


settings = Settings()
