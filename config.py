"""
Configuración de la aplicación
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Clase de configuración para la aplicación"""
    
    # AFIP/ARCA
    AFIP_CUIT = os.getenv("AFIP_CUIT", "20374319559")
    AFIP_ENVIRONMENT = os.getenv("AFIP_ENVIRONMENT", "dev")
    AFIP_WSID = os.getenv("AFIP_WSID", "wsfe")
    
    # Afip SDK API (para autenticación)
    AFIP_SDK_URL = os.getenv("AFIP_SDK_URL", "https://app.afipsdk.com/api/v1")
    AFIP_SDK_ACCESS_TOKEN = os.getenv("AFIP_SDK_ACCESS_TOKEN", "")
    
    # Web Services SOAP AFIP (solo para facturación)
    WSFEV1_WSDL = os.getenv("WSFEV1_WSDL", "https://wswhomo.afip.gov.ar/wsfev1/service.asmx?WSDL")
    
    # Certificados (carpeta certificado-ultimo)
    CERT_PATH = os.getenv("CERT_PATH", "./certificado-ultimo/certificado.pem")
    KEY_PATH = os.getenv("KEY_PATH", "./certificado-ultimo/private.key")
    
    # Punto de Venta
    PUNTO_VENTA = int(os.getenv("PUNTO_VENTA", "1"))
    
    # Tipos de comprobante (WSFEv1)
    TIPO_COMPROBANTE_A = 1  # Factura A
    TIPO_COMPROBANTE_B = 6  # Factura B
    TIPO_COMPROBANTE_C = 11  # Factura C
    TIPO_COMPROBANTE_M = 51  # Factura M
    
    # Tipos de documento
    TIPO_DOC_CUIT = 80
    TIPO_DOC_CUIL = 86
    TIPO_DOC_DNI = 96
    
    # Conceptos
    CONCEPTO_PRODUCTOS = 1
    CONCEPTO_SERVICIOS = 2
    CONCEPTO_PRODUCTOS_Y_SERVICIOS = 3


config = Config()
