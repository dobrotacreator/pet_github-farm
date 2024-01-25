import asyncio
import os
import time

from common.config.settings import settings
from common.core.exceptions import EmptyUnusedEmailsError, IPChangeError, ThirdAPIError
from common.logger import logger
from driver.selenium_driver import SeleniumDriver
from services.email import EmailService
from services.github import GithubService
from services.proxy import ProxyService
from utils.cookie_checker import CookieChecker
from utils.email_parser import EmailParser
from utils.json_to_netscape import JsonToNetscapeConverter


def authenticate(s: str) -> None:
    pass


def start_accounts_creating(emails_path: str) -> None:
    async def _start_accounts_creating() -> None:
        emails = EmailParser(emails_path).get_email_accounts()
        email_service = EmailService(emails, settings.email.imap_host)
        # proxy_service = ProxyService(
        #     host=settings.proxy.host,
        #     port=settings.proxy.port,
        #     username=settings.proxy.username,
        #     password=settings.proxy.password,
        # )
        while True:
            try:
                # logger.debug(f"Waiting for IP changing...")
                # while True:
                #     try:
                #         proxy_https = await proxy_service.get_proxy_https_with_updated_ip()
                #         break
                #     except IPChangeError:
                #         time.sleep(10)
                # logger.debug(f"IP has successfully changed. Continue...")
                # with SeleniumDriver(proxy_https=proxy_https) as driver:
                with SeleniumDriver(proxy_https='') as driver:
                    github_service = GithubService(driver, email_service)
                    account = github_service.create_account()
                    account_json_path = settings.github.json_accounts_dir + account.username + '.json'
                    os.makedirs(settings.github.json_accounts_dir, exist_ok=True)
                    account.save_to_json(account_json_path)
                    account_netscape_path = settings.github.netscape_accounts_dir + account.username + '.txt'
                    os.makedirs(settings.github.netscape_accounts_dir, exist_ok=True)
                    try:
                        JsonToNetscapeConverter(account_json_path, account_netscape_path).convert()
                        checker = CookieChecker(settings.github.netscape_accounts_dir)
                        is_valid = await checker.is_netscape_github_cookie_valid(account.username + '.txt')
                        logger.info(f"GitHub account {account.email}:{account.password} successfully created!\n"
                                    f"Valid status: {is_valid}")
                    except KeyError:
                        logger.error("Invalid json of cookie, couldn't create netscape")
            except EmptyUnusedEmailsError:
                logger.info("Unused emails are over")
                break
            except ThirdAPIError:
                logger.error("Unexpected server error when requesting an IP change")
                break
            except Exception as e:
                logger.error(f"An unexpected error has occurred: {e}\n\nContinue...")
                continue

    asyncio.run(_start_accounts_creating())


def check_github_cookies(path: str) -> None:
    asyncio.run(CookieChecker(path).check_cookies())


# TODO: Add anticaptcha
# TODO: Add DB
# TODO: Add web interface...
# TODO: ...with go lang service for checker
if __name__ == "__main__":
    try:
        while True:
            choose = int(input("Options:\n1. Authenticate\n2. Create accounts\n3. Check accounts\n4. Exit\n"))
            match choose:
                case 1:
                    authenticate(input("Enter the authentication code: "))
                case 2:
                    try:
                        # start_accounts_creating(input("Enter the path of the emails file: "))
                        start_accounts_creating('/home/aboba/Загрузки/1.txt')
                    except KeyboardInterrupt:
                        pass
                case 3:
                    check_github_cookies(input("Enter the path of the cookie directory: "))
                case 4:
                    break
                case _:
                    logger.error("Invalid choose")
    except KeyboardInterrupt:
        logger.info('Program terminated')
