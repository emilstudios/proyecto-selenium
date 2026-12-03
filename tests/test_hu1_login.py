from pages.login_page import LoginPage


def test_hu1_login_camino_feliz(driver):
    """HU1 aceptación: credenciales válidas llevan al dashboard."""
    LoginPage(driver).iniciar_sesion("admin", "admin123")
    assert "/dashboard" in driver.current_url


def test_hu1_login_negativo(driver):
    """HU1 rechazo: credenciales incorrectas muestran error."""
    login = LoginPage(driver)
    login.iniciar_sesion("admin", "incorrecta")
    assert "Credenciales inválidas" in login.mensaje()
    assert "/dashboard" not in driver.current_url


def test_hu1_login_limites(driver):
    """HU1 límites: más de 50 caracteres es rechazado."""
    login = LoginPage(driver)
    login.iniciar_sesion("a" * 51, "b" * 51)
    assert "longitud máxima 50" in login.mensaje()
    assert "/dashboard" not in driver.current_url