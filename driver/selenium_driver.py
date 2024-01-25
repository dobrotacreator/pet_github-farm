from fake_useragent import UserAgent
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.remote.webdriver import WebDriver
from seleniumwire.webdriver import Firefox

from common.config.settings import settings


class SeleniumDriver:
    def __init__(self, *, binary_location=settings.driver.binary_location, proxy_https: str = ''):
        user_agent = UserAgent()
        self.__seleniumwire_options = {
            'proxy': {
                'no_proxy': 'localhost,127.0.0.1',
            },
        }
        if proxy_https:
            self.__seleniumwire_options['proxy']['https'] = proxy_https
        self.__options = Options()
        self.__options.binary_location = binary_location
        self.__options.set_preference("dom.webdriver.enabled", False)
        self.__options.set_preference('useAutomationExtension', False)
        self.__options.set_preference("general.useragent.override", user_agent.random)
        self.__options.set_preference("intl.accept_languages", "en-US")
        self.__options.set_preference("privacy.clearOnShutdown.cache", True)
        self.__options.set_preference("privacy.clearOnShutdown.cookies", True)
        self.__options.set_preference("privacy.clearOnShutdown.offlineApps", True)
        self.__options.set_preference("privacy.clearOnShutdown.siteSettings", True)
        self.__options.set_preference("privacy.sanitize.sanitizeOnShutdown", True)
        self.__options.add_argument('--disable-blink-features=AutomationControlled')
        self.__options.add_argument('--disable-notifications')
        self.__options.add_argument('--no-sandbox')
        self.__options.add_argument('--disable-dev-shm-usage')
        self.__options.add_argument('--disable-gpu')
        self.__options.add_argument('--mute-audio')
        self.__options.add_argument('--ignore-certificate-errors')
        self.__options.add_argument('--disable-web-security')
        self.__options.add_argument('--disable-logging')
        # self.__options.add_argument('--headless')

    def __enter__(self) -> WebDriver:
        self.driver = Firefox(options=self.__options, seleniumwire_options=self.__seleniumwire_options)
        self.driver.implicitly_wait(20)
        self.driver.delete_all_cookies()
        return self.driver

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.driver.delete_all_cookies()
        self.driver.quit()
        if exc_type is not None:
            raise
        return True
