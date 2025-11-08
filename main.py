"""
API de Facturación con AFIP/ARCA
Facturador para facturas tipo B con carga masiva desde Excel
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import os
import shutil
from datetime import datetime
from pathlib import Path

from config import config
from services.arca_auth import wsaa_service
from services.facturacion import facturacion_service
from services.excel_processor import excel_processor_service
from models.schemas import (
    FacturaCreate,
    FacturaResponse,
    FacturacionLoteResponse,
    TokenResponse,
    UltimoComprobanteResponse
)

# Crear la aplicación FastAPI
app = FastAPI(
    title="API Facturación AFIP/ARCA",
    description="API para facturación tipo B con AFIP a través de ARCA",
    version="1.0.0"
)

# Configurar CORS para el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios específicos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Montar archivos estáticos del frontend
frontend_path = Path(__file__).parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

# Directorio para archivos temporales
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/")
async def root():
    """Redirigir a la interfaz web"""
    frontend_index = Path(__file__).parent / "frontend" / "index.html"
    if frontend_index.exists():
        with open(frontend_index, 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    
    # Fallback si no existe el frontend
    return {
        "mensaje": "API de Facturación AFIP/ARCA",
        "version": "1.0.0",
        "endpoints": {
            "autenticacion": "/auth/token",
            "factura_individual": "/facturacion/factura",
            "facturacion_lote": "/facturacion/lote",
            "facturacion_excel": "/facturacion/excel",
            "descargar_template": "/facturacion/template",
            "ultimo_comprobante": "/facturacion/ultimo-comprobante"
        }
    }


@app.get("/auth/token", response_model=TokenResponse)
async def obtener_token():
    """
    Obtiene un token de autenticación de ARCA/AFIP
    
    Returns:
        TokenResponse con token, sign y fecha de expiración
    """
    try:
        token_data = wsaa_service.get_token()
        return JSONResponse(content=token_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/auth/refresh")
async def renovar_token():
    """
    Fuerza la renovación del token de autenticación
    
    Returns:
        TokenResponse con nuevo token
    """
    try:
        token_data = wsaa_service.refresh_token()
        return JSONResponse(content=token_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/facturacion/ultimo-comprobante", response_model=UltimoComprobanteResponse)
async def obtener_ultimo_comprobante(
    punto_venta: int = config.PUNTO_VENTA,
    tipo_comprobante: int = config.TIPO_COMPROBANTE_B
):
    """
    Obtiene el último número de comprobante autorizado
    
    Args:
        punto_venta: Punto de venta (default: configurado en .env)
        tipo_comprobante: Tipo de comprobante (default: 6 para Factura B)
    
    Returns:
        UltimoComprobanteResponse con el último número
    """
    try:
        ultimo_nro = facturacion_service.obtener_ultimo_comprobante(punto_venta, tipo_comprobante)
        return {
            "punto_venta": punto_venta,
            "tipo_comprobante": tipo_comprobante,
            "ultimo_numero": ultimo_nro
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/facturacion/factura", response_model=FacturaResponse)
async def crear_factura(factura: FacturaCreate):
    """
    Crea una factura tipo B individual
    
    Args:
        factura: Datos de la factura según schema FacturaCreate
    
    Returns:
        FacturaResponse con CAE y detalles de la factura
    """
    try:
        resultado = facturacion_service.crear_factura_b(factura.dict())
        return JSONResponse(content=resultado)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/facturacion/lote", response_model=FacturacionLoteResponse)
async def facturar_lote(facturas: List[FacturaCreate]):
    """
    Procesa un lote de facturas tipo B
    
    Args:
        facturas: Lista de facturas según schema FacturaCreate
    
    Returns:
        FacturacionLoteResponse con resultados de cada factura
    """
    try:
        # Convertir a diccionarios
        facturas_dict = [f.dict() for f in facturas]
        
        # Procesar lote
        resultados = facturacion_service.facturar_lote(facturas_dict)
        
        # Contar exitosas y fallidas
        exitosas = sum(1 for r in resultados if r.get("status") == "success")
        fallidas = len(resultados) - exitosas
        
        return {
            "total_procesadas": len(resultados),
            "exitosas": exitosas,
            "fallidas": fallidas,
            "resultados": resultados
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/facturacion/excel", response_model=FacturacionLoteResponse)
async def facturar_desde_excel(file: UploadFile = File(...)):
    """
    Procesa facturas desde un archivo Excel
    
    Args:
        file: Archivo Excel con columnas requeridas
    
    Returns:
        FacturacionLoteResponse con resultados de cada factura
    """
    # Validar extensión
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="El archivo debe ser Excel (.xlsx o .xls)")
    
    # Guardar archivo temporalmente
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    temp_file = os.path.join(UPLOAD_DIR, f"facturas_{timestamp}_{file.filename}")
    
    try:
        # Guardar archivo
        with open(temp_file, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Procesar Excel
        facturas = excel_processor_service.procesar_excel(temp_file)
        
        if not facturas:
            raise HTTPException(status_code=400, detail="El Excel no contiene datos válidos")
        
        # Facturar lote
        resultados = facturacion_service.facturar_lote(facturas)
        
        # Contar exitosas y fallidas
        exitosas = sum(1 for r in resultados if r.get("status") == "success")
        fallidas = len(resultados) - exitosas
        
        return {
            "total_procesadas": len(resultados),
            "exitosas": exitosas,
            "fallidas": fallidas,
            "resultados": resultados
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Limpiar archivo temporal
        if os.path.exists(temp_file):
            os.remove(temp_file)


@app.get("/facturacion/template")
async def descargar_template():
    """
    Descarga un archivo Excel de ejemplo con las columnas necesarias
    
    Returns:
        Archivo Excel de ejemplo
    """
    try:
        template_path = os.path.join(UPLOAD_DIR, "template_facturas.xlsx")
        
        # Crear template si no existe
        if not os.path.exists(template_path):
            excel_processor_service.crear_excel_template(template_path)
        
        return FileResponse(
            template_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename="template_facturas.xlsx"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Endpoint de health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "configuracion": {
            "cuit": config.AFIP_CUIT,
            "ambiente": config.AFIP_ENVIRONMENT,
            "punto_venta": config.PUNTO_VENTA
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
