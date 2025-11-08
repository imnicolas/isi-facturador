"""
Schemas de Pydantic para validación de datos
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime


class FacturaBase(BaseModel):
    """Schema base para factura"""
    numero_documento: str = Field(..., description="Número de documento del cliente (CUIT/CUIL/DNI)")
    tipo_documento: Optional[int] = Field(80, description="Tipo de documento (80=CUIT, 86=CUIL, 96=DNI)")
    importe_neto: float = Field(..., gt=0, description="Importe neto gravado")
    importe_iva: Optional[float] = Field(0, ge=0, description="Importe de IVA")
    importe_total: float = Field(..., gt=0, description="Importe total de la factura")
    importe_exento: Optional[float] = Field(0, ge=0, description="Importe exento")
    importe_tributos: Optional[float] = Field(0, ge=0, description="Importe de tributos")
    concepto: Optional[int] = Field(2, description="Concepto (1=Productos, 2=Servicios, 3=Productos y Servicios)")
    punto_venta: Optional[int] = Field(1, description="Punto de venta")
    fecha: Optional[str] = Field(None, description="Fecha de factura (YYYYMMDD)")
    fecha_servicio_desde: Optional[str] = Field(None, description="Fecha de inicio del servicio (YYYYMMDD)")
    fecha_servicio_hasta: Optional[str] = Field(None, description="Fecha de fin del servicio (YYYYMMDD)")
    fecha_vencimiento_pago: Optional[str] = Field(None, description="Fecha de vencimiento de pago (YYYYMMDD)")
    moneda: Optional[str] = Field("PES", description="Código de moneda")
    cotizacion: Optional[float] = Field(1, description="Cotización de la moneda")
    
    @validator('numero_documento')
    def validar_documento(cls, v):
        """Valida que el documento solo contenga números"""
        if not v.isdigit():
            raise ValueError('El número de documento debe contener solo dígitos')
        return v
    
    @validator('fecha', 'fecha_servicio_desde', 'fecha_servicio_hasta', 'fecha_vencimiento_pago', pre=True, always=True)
    def validar_fecha(cls, v):
        """Valida formato de fecha"""
        if v is None:
            return datetime.now().strftime("%Y%m%d")
        
        # Si es string, validar formato
        if isinstance(v, str):
            if len(v) != 8 or not v.isdigit():
                raise ValueError('La fecha debe estar en formato YYYYMMDD')
        
        return v


class FacturaCreate(FacturaBase):
    """Schema para crear una factura"""
    pass


class FacturaResponse(BaseModel):
    """Schema de respuesta de factura creada"""
    status: str
    numero_comprobante: Optional[int] = None
    punto_venta: Optional[int] = None
    tipo_comprobante: Optional[int] = None
    cae: Optional[str] = None
    cae_vencimiento: Optional[str] = None
    error: Optional[str] = None
    fila_excel: Optional[int] = None


class FacturacionLoteResponse(BaseModel):
    """Schema de respuesta de facturación en lote"""
    total_procesadas: int
    exitosas: int
    fallidas: int
    resultados: List[FacturaResponse]


class TokenResponse(BaseModel):
    """Schema de respuesta de token"""
    token: str
    sign: str
    expires_at: Optional[str] = None


class UltimoComprobanteResponse(BaseModel):
    """Schema de respuesta de último comprobante"""
    punto_venta: int
    tipo_comprobante: int
    ultimo_numero: int
