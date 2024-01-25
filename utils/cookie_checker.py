import os
import shutil

from tqdm import tqdm

from common.config.settings import settings
from common.core.exceptions import InvalidCookieFormatError
from common.logger import logger
from utils.url_data import get_response_from_url


class CookieChecker:

    def __init__(self, path: str):
        self.__valid_dir = settings.checker.valid_dir
        self.__invalid_dir = settings.checker.invalid_dir
        os.makedirs(self.__valid_dir, exist_ok=True)
        os.makedirs(self.__invalid_dir, exist_ok=True)
        self.__path = path
        self.__files = os.listdir(path)

    async def check_cookies(self) -> None:
        total = 0
        valid = 0
        invalid = 0
        for file in tqdm(self.__files, desc="Checking cookies", colour="blue"):
            try:
                match await self.is_netscape_github_cookie_valid(file):
                    case False:
                        invalid += 1
                    case True:
                        valid += 1
                total += 1
            except InvalidCookieFormatError:
                logger.warning(f"Invalid cookie format, file: {file}")
        logger.info(f"Total checked cookies: {total}\nValid cookies: {valid}\nInvalid cookies: {invalid}")

    async def is_netscape_github_cookie_valid(self, file_name: str) -> bool:
        if file_name.endswith(".txt"):
            file_path = os.path.join(self.__path, file_name)
            with open(file_path, "r") as f:
                lines = f.readlines()
                for line in lines:
                    parts = line.split("\t")
                    if "dotcom_user" in parts:
                        response = await get_response_from_url(f"https://github.com/{parts[-1][:-2]}")
                        match response.status:
                            case 404:
                                shutil.copy(file_path, self.__invalid_dir)
                                return False
                            case 200:
                                shutil.copy(file_path, self.__valid_dir)
                                return True
        raise InvalidCookieFormatError
