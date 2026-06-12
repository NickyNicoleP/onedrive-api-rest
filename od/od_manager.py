import httpx
from auth.auth_manager import AuthManager
from config import GRAPH_BASE_URL

class OneDriveManager:
    def __init__(self):
        self.auth = AuthManager()
        self.base_url = GRAPH_BASE_URL

    async def list_root_items(self):
        """Lista archivos y carpetas en la raíz de OneDrive"""
        headers = self.auth.get_auth_header()
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/me/drive/root/children",
                headers=headers
            )
            response.raise_for_status()
            return response.json()

    async def upload_file(self, path: str, content: bytes):
        """
        Sube un archivo a OneDrive en la ruta especificada.
        path: ruta completa dentro de OneDrive, ej: "carpeta/archivo.txt"
        content: bytes del contenido del archivo
        """
        headers = self.auth.get_auth_header()
        headers["Content-Type"] = "application/octet-stream"
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{self.base_url}/me/drive/root:/{path}:/content",
                headers=headers,
                content=content
            )
            response.raise_for_status()
            return response.json()

    async def delete_item(self, item_id: str):
        """Elimina un archivo o carpeta por su ID"""
        headers = self.auth.get_auth_header()
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.base_url}/me/drive/items/{item_id}",
                headers=headers
            )
            return response.status_code == 204

    async def get_item_by_id(self, item_id: str):
        """Obtiene metadatos de un archivo por ID"""
        headers = self.auth.get_auth_header()
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/me/drive/items/{item_id}",
                headers=headers
            )
            response.raise_for_status()
            return response.json()