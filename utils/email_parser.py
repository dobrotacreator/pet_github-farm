from pydantic import ValidationError

from common.logger import logger
from common.schemas.email import EmailAccount


class EmailParser:

    def __init__(self, emails_path: str):
        self.__emails_path = emails_path

    def get_email_accounts(self) -> list[EmailAccount]:
        with open(self.__emails_path, 'r', encoding='utf-8') as f:
            result = []
            for line in f:
                try:
                    items = line.strip().split(':')
                    result.append(EmailAccount(address=items[0], password=items[1]))
                except ValidationError:
                    logger.warning(f"Invalid 'email:password' string: {line}")
        return result
