import os
from fastapi import FastAPI, UploadFile, File, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import httpx
from msal import PublicClientApplication
import openpyxl
from io import BytesIO

# ANULAR VARIABLES SSL
os.environ["REQUESTS_CA_BUNDLE"] = ""
os.environ["CURL_CA_BUNDLE"] = ""
os.environ["OPENSSL_CONF"] = ""

# CONFIGURACIÓN DIRECTA (reemplaza CLIENT_ID si es necesario)
CLIENT_ID = "2c9a273b-82ef-4e8e-8b7c-f38130bddd5c"
TENANT_ID = "consumers"
SCOPES = ["Files.ReadWrite.All", "User.Read"]
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"

# ========== MODELOS DE RESPUESTA ==========
class FileItem(BaseModel):
    id: str
    name: str
    folder: bool

class UploadData(BaseModel):
    id: str
    name: str

class ExcelData(BaseModel):
    id: str
    name: str

class SuccessResponse(BaseModel):
    success: bool
    data: Any = None
    message: Optional[str] = None

class FileListResponse(SuccessResponse):
    data: List[FileItem]

class UploadResponse(SuccessResponse):
    data: UploadData

class ExcelResponse(SuccessResponse):
    data: ExcelData

class DeleteResponse(SuccessResponse):
    data: None = None

class ExcelRequest(BaseModel):
    name: str
    data: Dict[str, Any]

# ========== AUTENTICACIÓN ==========
class AuthManager:
    def __init__(self):
        self.app = PublicClientApplication(CLIENT_ID, authority=AUTHORITY)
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
        result = self.app.acquire_token_interactive(scopes=SCOPES)
        if "access_token" in result:
            self._token = result["access_token"]
            return self._token
        raise Exception("No se pudo obtener token")
    def get_auth_header(self):
        return {"Authorization": f"Bearer {self.get_token()}"}

auth = AuthManager()
app = FastAPI(title="OneDrive API - Feria")

# ========== FUNCIÓN AUXILIAR EXCEL ==========
def create_excel(data: dict) -> BytesIO:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Reporte"
    ws["A1"] = "Clave"
    ws["B1"] = "Valor"
    row = 2
    for key, value in data.items():
        ws[f"A{row}"] = str(key)
        ws[f"B{row}"] = str(value)
        row += 1
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output

# ========== ENDPOINTS ==========
@app.get("/folders", response_model=FileListResponse)
async def list_folders():
    headers = auth.get_auth_header()
    async with httpx.AsyncClient() as client:
        resp = await client.get("https://graph.microsoft.com/v1.0/me/drive/root/children", headers=headers)
        resp.raise_for_status()
        data = resp.json()
        items = [FileItem(id=i["id"], name=i["name"], folder="folder" in i) for i in data.get("value", [])]
        return FileListResponse(success=True, data=items)

@app.post("/upload", response_model=UploadResponse)
async def upload_file(path: str = Query(...), file: UploadFile = File(...)):
    content = await file.read()
    headers = auth.get_auth_header()
    headers["Content-Type"] = "application/octet-stream"
    async with httpx.AsyncClient() as client:
        resp = await client.put(f"https://graph.microsoft.com/v1.0/me/drive/root:/{path}:/content", headers=headers, content=content)
        resp.raise_for_status()
        result = resp.json()
        return UploadResponse(success=True, data=UploadData(id=result["id"], name=result["name"]))

@app.post("/files/excel", response_model=ExcelResponse)
async def create_excel_report(excel_request: ExcelRequest):
    excel_file = create_excel(excel_request.data)
    content = excel_file.getvalue()
    headers = auth.get_auth_header()
    headers["Content-Type"] = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    async with httpx.AsyncClient() as client:
        resp = await client.put(f"https://graph.microsoft.com/v1.0/me/drive/root:/{excel_request.name}.xlsx:/content", headers=headers, content=content)
        resp.raise_for_status()
        result = resp.json()
        return ExcelResponse(success=True, data=ExcelData(id=result["id"], name=result["name"]))

@app.delete("/delete/{item_id}", response_model=DeleteResponse)
async def delete_item(item_id: str):
    headers = auth.get_auth_header()
    async with httpx.AsyncClient() as client:
        resp = await client.delete(f"https://graph.microsoft.com/v1.0/me/drive/items/{item_id}", headers=headers)
        return DeleteResponse(success=resp.status_code == 204)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)