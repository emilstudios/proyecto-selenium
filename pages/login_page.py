from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import StaleElementReferenceException

URL_BASE = "http://localhost:5000"


class LoginPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(
            driver, 10, ignored_exceptions=(StaleElementReferenceException,)
        )

    def abrir(self):
        self.driver.get(f"{URL_BASE}/login")

    def iniciar_sesion(self, usuario, clave):
        self.abrir()
        self.driver.find_element(By.ID, "usuario").send_keys(usuario)
        self.driver.find_element(By.ID, "clave").send_keys(clave)
        self.driver.find_element(By.ID, "btn-login").click()
        # Espera a llegar al dashboard o a que aparezca un mensaje de error
        self.wait.until(
            lambda d: "/dashboard" in d.current_url
            or d.find_element(By.ID, "mensaje").text.strip() != ""
        )

    def mensaje(self):
        return self.driver.find_element(By.ID, "mensaje").text