from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


# ==================================================
# VALID CUSTOMER LOGIN
# ==================================================

def test_customer_login(customer_browser):

    assert "My Orders" in customer_browser.page_source

    print("Customer login successful.")


# ==================================================
# INVALID CUSTOMER LOGIN
# ==================================================

def test_invalid_customer_login(driver, wait):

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

    password.send_keys("incorrect_password")

    driver.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    ).click()

    # Wait for authentication error.

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(), 'Incorrect')]")
        )
    )

    assert "My Orders" not in driver.page_source

    assert driver.find_element(
        By.CSS_SELECTOR,
        "input[type='email']"
    ).is_displayed()

    print("Invalid credentials correctly rejected.")
# ==================================================
# VALID ADMIN LOGIN
# ==================================================

def test_admin_login(admin_browser):

    assert admin_browser.execute_script(
        "return sessionStorage.getItem('admin_access_token')"
    )

    print("Admin login successful.")


# ==================================================
# INVALID ADMIN LOGIN
# ==================================================

def test_invalid_admin_login(driver, wait):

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

    password.send_keys("incorrect_password")

    driver.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    ).click()

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(), 'Incorrect')]")
        )
    )

    assert admin_browser_token_absent(driver)

    print("Invalid admin credentials correctly rejected.")


def admin_browser_token_absent(driver):

    return driver.execute_script(
        "return sessionStorage.getItem('admin_access_token')"
    ) is None    