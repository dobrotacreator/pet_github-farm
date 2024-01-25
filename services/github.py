import time

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait

from common.core.exceptions import ReceivingGitHubRegistrationCodeError, EmailLoggingError
from common.logger import logger
from common.schemas.github import GithubAccount
from services.email import EmailService


class GithubService:

    def __init__(self, driver: WebDriver, email_service: EmailService) -> None:
        self.__driver = driver
        self.__email_service = email_service

    def create_account(self) -> GithubAccount:
        try:
            email_account = self.__email_service.get_unused_email_account()
            github_account = GithubAccount(
                username=email_account.address.split('@')[0],
                email=email_account.address,
                password=email_account.password,
            )
            registration_code = self.__receive_registration_code(github_account)
            self.__complete_registration(registration_code)
            github_account.cookies = self.__driver.get_cookies()
            # self.__create_repository()
            return github_account
        except (ReceivingGitHubRegistrationCodeError, EmailLoggingError):
            logger.info("Next account creation...")
            self.create_account()

    def __complete_registration(self, registration_code: str) -> None:
        time.sleep(5)
        self.__enter_registration_code(registration_code)

    def __receive_registration_code(self, github_account: GithubAccount) -> str:
        self.__create_request_for_registration_code(github_account)
        try:
            registration_code = self.__email_service.wait_for_github_registration_code()
        except ReceivingGitHubRegistrationCodeError:
            self.__resend_registration_code()
            registration_code = self.__email_service.wait_for_github_registration_code()
        return registration_code

    def __resend_registration_code(self):
        self.__driver.find_element(
            By.XPATH,
            value='/html/body/div[1]/div[5]/div[4]/main/div/div[1]/div[2]/form/input[1]',
        ).click()
        time.sleep(6)

    def __create_request_for_registration_code(self, github_account: GithubAccount) -> None:
        self.__open_github_sign_up_page()
        self.__insert_user_data_fields(github_account)
        self.__solve_captcha()

    def __open_github_sign_up_page(self) -> None:
        self.__driver.get("https://github.com/join")
        self.__driver.maximize_window()
        time.sleep(6)

    def __insert_user_data_fields(self, github_account: GithubAccount) -> None:
        self.__driver.find_element(By.ID, value='user_login').send_keys(github_account.username)
        time.sleep(2)
        self.__driver.find_element(By.ID, value='user_email').send_keys(github_account.email)
        time.sleep(2)
        self.__driver.find_element(By.ID, value='user_password').send_keys(github_account.password)
        time.sleep(2)
        self.__driver.find_element(By.ID, value='all_emails').click()
        time.sleep(2)

    def __solve_captcha(self):
        signup_button = self.__driver.find_element(By.XPATH, '//*[@id="signup_button"]')
        self.__driver.execute_script("arguments[0].scrollIntoView();", signup_button)
        time.sleep(10)
        WebDriverWait(self.__driver, 40).until(expected_conditions.element_to_be_clickable(signup_button)).click()

    def __create_repository(self) -> None:
        WebDriverWait(self.__driver, 60).until(expected_conditions.element_to_be_clickable(
            (By.XPATH, '/html/body/div[1]/div[6]/div/div/aside/div/div/loading-context/div/div[1]/div/div/a[1]')
        )).click()
        self.__driver.find_element(
            By.XPATH,
            value='/html/body/div[1]/div[6]/main/react-app/div/form/div[3]/div[1]/div[1]/div[2]/button',
        ).click()
        self.__driver.find_element(By.ID, value=':r9:').click()
        license_button = self.__driver.find_element(By.ID, value=':rh:')
        self.__driver.execute_script("arguments[0].scrollIntoView();", license_button)
        license_button.click()
        self.__driver.find_element(By.ID, value=':ro:').click()
        self.__driver.find_element(
            By.XPATH,
            value='/html/body/div[1]/div[6]/main/react-app/div/form/div[5]/button/span/span',
        ).click()

    def __enter_registration_code(self, registration_code: str) -> None:
        for i in range(8):
            self.__enter_registration_field(i + 1, registration_code[i])
            time.sleep(1)

    def __enter_registration_field(self, field_number: int, part_registration_code: str) -> None:
        self.__driver.find_element(
            By.XPATH,
            value=f'/html/body/div[1]/div[5]/div[4]/main/div/'
                  f'div[1]/div[1]/div/launch-code/form/fieldset/div/input[{field_number}]'
        ).send_keys(part_registration_code)
