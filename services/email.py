import email
import imaplib
import re
import time
from typing import Optional

from common.core.exceptions import EmptyUnusedEmailsError, ReceivingGitHubRegistrationCodeError, EmailLoggingError
from common.logger import logger
from common.schemas.email import EmailAccount


class EmailService:

    def __init__(self, emails: list[EmailAccount], imap_host: str):
        self.__current_email: Optional[EmailAccount] = None
        self.__unused_emails: list[EmailAccount] = emails
        self.__imap_host: str = imap_host

    def get_unused_email_account(self) -> EmailAccount:
        try:
            self.__current_email = self.__unused_emails.pop()
            return self.__current_email
        except IndexError:
            raise EmptyUnusedEmailsError

    def wait_for_github_registration_code(self) -> str:
        mail = imaplib.IMAP4_SSL(self.__imap_host)
        typ, _ = mail.login(self.__current_email.address, self.__current_email.password)
        if typ == "OK":
            mail.select('inbox')
            end_time = time.time() + 60
            logger.debug(f"Waiting message for {self.__current_email}")
            while time.time() < end_time:
                _, data = mail.search(None, '(ALL)')
                mail_ids = data[0]
                id_list = mail_ids.split()
                if id_list:
                    for i in id_list:
                        _, data = mail.fetch(i, '(RFC822)')
                        for response_part in data:
                            if isinstance(response_part, tuple):
                                msg = email.message_from_bytes(response_part[1])
                                email_from = msg['from']
                                if "GitHub" in email_from:
                                    payload = msg.get_payload()
                                    for part in payload:
                                        if (
                                                part.get_content_maintype() == 'text'
                                                and part.get_content_subtype() == 'plain'
                                        ):
                                            result = re.search("\\b\\d{8}\\b", part.get_payload())
                                            if result is not None:
                                                code = result.group()
                                                logger.info(
                                                    f"The code for {self.__current_email} has been received: {code}"
                                                )
                                                return code
            logger.error(f"The email for {self.__current_email} did not arrive in 60 seconds")
            raise ReceivingGitHubRegistrationCodeError
        else:
            logger.error(f"Couldn't log in to {self.__current_email}")
            raise EmailLoggingError
