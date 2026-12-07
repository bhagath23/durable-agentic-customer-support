import os

import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture
def driver():

    browser = webdriver.Chrome()

    browser.maximize_window()

    yield browser

    browser.quit()


@pytest.fixture
def wait(driver):

    return WebDriverWait(driver, 30)


@pytest.fixture
def customer_browser(driver, wait):

    driver.get("http://localhost:5173")

    email = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[type='email']")
        )
    )

    password = driver.find_element(
        By.CSS_SELECTOR,
        "input[type='password']"
    )

    email.send_keys("kiran@gmail.com")

    password.send_keys(
        os.environ["E2E_CUSTOMER_PASSWORD"]
    )

    driver.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    ).click()

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='My Orders']")
        )
    )

    return driver
@pytest.fixture
def admin_browser(driver, wait):

    driver.get("http://localhost:5174")

    email = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[type='email']")
        )
    )

    password = driver.find_element(
        By.CSS_SELECTOR,
        "input[type='password']"
    )

    email.send_keys("admin@support.com")

    password.send_keys(
        os.environ["E2E_ADMIN_PASSWORD"]
    )

    driver.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    ).click()

    wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(., 'Sign out')]")
        )
    )

    return driver