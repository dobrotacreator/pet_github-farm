import io
from time import sleep

import cv2
import numpy as np
from PIL import Image
from fake_useragent import UserAgent
from faker import Faker
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from seleniumwire.webdriver import Firefox

faker = Faker(locale='en_US')
user_name = faker.user_name() + faker.user_name()
password = faker.password()

user_agent = UserAgent()
options = Options()

proxy_username = 'fgrlkbxt'
proxy_password = 'cs01nzezlfen'
seleniumwire_options = {
    'proxy': {
        'http': f'http://{proxy_username}:{proxy_password}@185.199.229.156:7492',
        'no_proxy': 'localhost,127.0.0.1',
    },
}

options.binary_location = '/usr/bin/firefox'
options.set_preference("dom.webdriver.enabled", False)
options.set_preference('useAutomationExtension', False)
options.set_preference("general.useragent.override", user_agent.firefox)
options.set_preference("intl.accept_languages", "en-US")
options.set_preference("browser.privatebrowsing.autostart", True)
options.set_preference("privacy.clearOnShutdown.cache", True)
options.set_preference("privacy.clearOnShutdown.cookies", True)
options.set_preference("privacy.clearOnShutdown.offlineApps", True)
options.set_preference("privacy.clearOnShutdown.siteSettings", True)
options.set_preference("privacy.sanitize.sanitizeOnShutdown", True)
options.add_argument('--disable-blink-features=AutomationControlled')
options.add_argument('--disable-notifications')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--disable-gpu')
options.add_argument('--incognito')
options.add_argument('--mute-audio')
options.add_argument('--ignore-certificate-errors')
options.add_argument('--disable-web-security')
options.add_argument('--disable-logging')
# options.add_argument('--headless')

service = Service()

driver = Firefox(options=options, service=service, seleniumwire_options=seleniumwire_options)
driver.implicitly_wait(20)
driver.delete_all_cookies()

driver.get("https://account.proton.me/mail/signup?plan=free&billing=12&minimumCycle=12&currency=EUR&ref=prctbl")
driver.maximize_window()
sleep(5)
iframe = driver.find_element(By.XPATH, "/html/body/div[1]/div[4]/div[1]/main/div[1]/div[2]/form/iframe")
driver.switch_to.frame(iframe)
driver.find_element(By.ID, "email").send_keys(user_name)
sleep(1)
driver.switch_to.default_content()
driver.find_element(By.ID, value='password').send_keys(password)
sleep(1)
driver.find_element(By.ID, value='repeat-password').send_keys(password)
sleep(1)
driver.find_element(By.XPATH, value='/html/body/div[1]/div[4]/div[1]/main/div[1]/div[2]/form/button').click()
sleep(5)

iframe = driver.find_element(By.XPATH, '/html/body/div[1]/div[4]/div/main/div/div[2]/div/div[2]/iframe')
driver.switch_to.frame(iframe)
iframe = driver.find_element(By.XPATH, '/html/body/iframe')
driver.switch_to.frame(iframe)
sleep(3)

captcha = driver.find_element(By.XPATH, value='/html/body/div/div/div/div/div/div/div[1]/canvas')
img = Image.open(io.BytesIO(captcha.screenshot_as_png))
w, h = img.size
x = int(-w / 2)
y = int(-h / 2)
img_array = np.frombuffer(captcha.screenshot_as_png, dtype=np.uint8)
img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
img_gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
ret, thresh = cv2.threshold(img_gray, 150, 255, cv2.THRESH_BINARY_INV)
contours, hierarchy = cv2.findContours(thresh, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
hierarchy = hierarchy[0]
for i, c in enumerate(contours):
    ca = cv2.contourArea(c)
    if hierarchy[i][2] < 0 and hierarchy[i][3] < 0:
        if 1500 < ca < 1800:
            M = cv2.moments(c)
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])
actions = ActionChains(driver)
actions.move_to_element_with_offset(captcha, x, y).click_and_hold().move_by_offset(cX - 27, cY - 34).release().perform()
driver.find_element(By.XPATH, value='/html/body/div/div/div/div/div/div/div[2]/button[1]').click()
driver.switch_to.default_content()
sleep(5)
driver.find_element(By.XPATH, value='/html/body/div[1]/div[4]/div/main/div/div[2]/form/button').click()
sleep(1)
driver.find_element(By.XPATH, value='/html/body/div[1]/div[4]/div/main/div/div[2]/form/button[2]').click()
sleep(1)
driver.find_element(By.XPATH, value='/html/body/div[4]/dialog/div/div[3]/div/button[1]').click()
sleep(5)
driver.find_element(By.XPATH, value='/html/body/div[4]/dialog/div/div/div[3]/div/div/footer/button').click()
driver.find_element(By.XPATH, value='/html/body/div[4]/dialog/div/div/div[3]/div/div/footer/button').click()
driver.find_element(By.XPATH, value='/html/body/div[4]/dialog/div/div/div[3]/div/div/footer/button').click()
print('done')
sleep(30)
driver.find_element(By.XPATH, value='/html/body/div[4]/dialog/div/div/div[3]/div/div/footer/button').click()
with open("../proton_mails.txt", "a") as file:
    file.write(f"{user_name}@proton.me:{password}\n")
driver.delete_all_cookies()
driver.quit()


# TODO: delete git mail
# TODO: different creds for git
class ProtonMailService:
    pass
