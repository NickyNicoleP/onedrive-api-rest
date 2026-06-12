from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class ExcelReportRequest(BaseModel):
    name: str
    data: Dict[str, Any]  # datos para el reporte, se puede personalizar

class FileInfo(BaseModel):
    id: str
    name: str
    size: Optional[int] = None
    last_modified: Optional[str] = None
    folder: Optional[bool] = False

class SuccessResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    data: Any = None