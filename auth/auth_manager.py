import os

# 👇 ANULAR LAS VARIABLES DE ENTORNO SSL (solución local)
os.environ["REQUESTS_CA_BUNDLE"] = ""
os.environ["CURL_CA_BUNDLE"] = ""
os.environ["OPENSSL_CONF"] = ""

# Ahora importamos msal (ya no usará la ruta inválida)
import msal
from config import CLIENT_ID, AUTHORITY, SCOPES

class AuthManager:
    def __init__(self):
        self.app = msal.PublicClientApplication(CLIENT_ID, authority=AUTHORITY)
        self._token = None

    def get_token(self):
        if self._token:
            return self._token

        accounts = self.app.get_accounts()
        if accounts:
            result = self.app.acquire_token_silent(SCOPES, account=accounts[0])
            if result and "access_token" in result:
                self._token = result["access_token"]
                return self._token

        # Primera vez: autenticación interactiva
        result = self.app.acquire_token_interactive(scopes=SCOPES)
        if "access_token" in result:
            self._token = result["access_token"]
            return self._token

        raise Exception("No se pudo obtener token de acceso")

    def get_auth_header(self):
        return {"Authorization": f"Bearer {self.get_token()}"}