from typing import Optional

from aiohttp import ClientSession, ClientConnectionError, ClientResponse

from common.core.exceptions import ThirdAPIError
from common.logger import logger


async def get_response_from_url(
        url: str,
        *,
        params: Optional[dict] = None,
        headers: Optional[dict] = None,
) -> ClientResponse:
    """Get response from url."""
    if params is None:
        params = {}
    async with ClientSession(headers=headers) as session:
        try:
            async with session.get(url, params=params) as response:
                return response
        except ClientConnectionError:
            pass


async def get_text_from_url(url: str, *, params: Optional[dict] = None, headers: Optional[dict] = None) -> str:
    """Get text data from url."""
    if params is None:
        params = {}
    async with ClientSession(headers=headers) as session:
        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.text(encoding="utf-8")
                else:
                    logger.error(f"Could not retrieve data from {url}. Error: {response}")
                    raise ThirdAPIError
        except ClientConnectionError:
            pass


async def get_json_from_url(url: str, *, params: Optional[dict] = None, headers: Optional[dict] = None) -> list | dict:
    """Get json data from url."""
    if params is None:
        params = {}
    async with ClientSession(headers=headers) as session:
        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.error(f"Could not retrieve data from {url}. Error: {response}")
                    raise ThirdAPIError
        except ClientConnectionError:
            pass


async def post_data_to_url(url: str, body: dict, *, headers: Optional[dict] = None) -> list | dict:
    """Post data to url."""
    async with ClientSession(headers=headers) as session:
        try:
            async with session.post(url, data=body) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.error(f"Could not post data to {url}. Error: {response}")
                    raise ThirdAPIError
        except ClientConnectionError:
            pass
