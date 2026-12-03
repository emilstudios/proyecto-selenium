import os
import sqlite3
import pytest
from datetime import datetime
from selenium import webdriver
from pytest_html import extras

from pages.login_page import LoginPage

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(RAIZ, "app", "productos.db")
CAPTURAS = os.path.join(RAIZ, "screenshots")


@pytest.fixture(autouse=True)
def base_limpia():
    """Deja la tabla de productos vacía antes de cada prueba."""
    with sqlite3.connect(DB) as c:
        c.execute("DELETE FROM productos")
    yield


@pytest.fixture
def driver():
    d = webdriver.Chrome()
    d.maximize_window()
    d.implicitly_wait(3)
    yield d
    d.quit()

@pytest.fixture
def sesion(driver):
    """Driver ya autenticado como admin y con el dashboard cargado."""
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC

    LoginPage(driver).iniciar_sesion("admin", "admin123")
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "tabla")))
    return driver


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    reporte = outcome.get_result()
    if reporte.when != "call":
        return
    drv = item.funcargs.get("driver")
    if drv is None:
        return
    os.makedirs(CAPTURAS, exist_ok=True)
    nombre = f"{item.name}_{datetime.now():%H%M%S}.png"
    ruta = os.path.join(CAPTURAS, nombre)
    try:
        drv.save_screenshot(ruta)
        lista = getattr(reporte, "extras", [])
        lista.append(extras.image(drv.get_screenshot_as_base64()))
        reporte.extras = lista
    except Exception:
        pass