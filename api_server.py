from fastapi import FastAPI, HTTPException, UploadFile, File, Query
from models.schemas import ExcelReportRequest, SuccessResponse
from od.od_manager import OneDriveManager
from utils.excel_generator import create_simple_excel

app = FastAPI(title="OneDrive Manager API", description="API REST para gestionar archivos en OneDrive", version="1.0.0")
od_manager = OneDriveManager()

@app.get("/folders", response_model=SuccessResponse, tags=["OneDrive"])
async def list_folders():
    try:
        result = await od_manager.list_root_items()
        items = []
        for item in result.get("value", []):
            items.append({
                "id": item["id"],
                "name": item["name"],
                "size": item.get("size"),
                "last_modified": item.get("lastModifiedDateTime"),
                "folder": "folder" in item
            })
        return SuccessResponse(success=True, data=items)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/files/upload", response_model=SuccessResponse, tags=["OneDrive"])
async def upload_file(
    path: str = Query(..., description="Ruta dentro de OneDrive, ej: 'carpeta/archivo.txt'"),
    file: UploadFile = File(...)
):
    try:
        content = await file.read()
        result = await od_manager.upload_file(path, content)
        return SuccessResponse(success=True, message=f"Archivo '{path}' subido", data={"id": result["id"], "name": result["name"]})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/files/excel", response_model=SuccessResponse, tags=["OneDrive"])
async def create_excel_report(report: ExcelReportRequest):
    try:
        excel_bytes = create_simple_excel(report.data)
        result = await od_manager.upload_file(f"{report.name}.xlsx", excel_bytes)
        return SuccessResponse(success=True, message=f"Excel '{report.name}.xlsx' creado", data={"id": result["id"], "name": result["name"]})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/items/{item_id}", response_model=SuccessResponse, tags=["OneDrive"])
async def delete_item(item_id: str):
    try:
        deleted = await od_manager.delete_item(item_id)
        if deleted:
            return SuccessResponse(success=True, message=f"Elemento {item_id} eliminado")
        else:
            raise HTTPException(status_code=404, detail="Elemento no encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/items/{item_id}", response_model=SuccessResponse, tags=["OneDrive"])
async def get_item(item_id: str):
    try:
        item = await od_manager.get_item_by_id(item_id)
        return SuccessResponse(success=True, data=item)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
