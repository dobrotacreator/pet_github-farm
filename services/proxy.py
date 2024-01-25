from common.config.settings import settings
from common.core.exceptions import EmptyProxyUpdatingLinkError, IPChangeError
from utils.url_data import get_text_from_url


class ProxyService:
    def __init__(self, host: str, port: str, username: str, password: str) -> None:
        self.__host = host
        self.__port = port
        self.__username = username
        self.__password = password
        self.__https_url = f"https://{self.__username}:{self.__password}@{self.__host}:{self.__port}"

    async def get_proxy_https_with_updated_ip(self) -> str:
        updating_link = settings.proxy.updating_link
        if updating_link:
            response = await get_text_from_url(updating_link)
            if "completed" in response:
                return self.__https_url
            else:
                raise IPChangeError
        raise EmptyProxyUpdatingLinkError
