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
    
    # Web Services SOAP AFIP - Determinado por AFIP_ENVIRONMENT
    # Homologación: https://wswhomo.afip.gov.ar/wsfev1/service.asmx?WSDL
    # Producción: https://servicios1.afip.gov.ar/wsfev1/service.asmx?WSDL
    WSFEV1_WSDL = os.getenv("WSFEV1_WSDL", None)
    
    # Certificados - Se determinan automáticamente según ambiente y CUIT
    # Producción + CUIT Nina (27377541621) -> certificado-nina/
    # Otros casos -> certificado-ultimo/ (homologación)
    CERT_PATH = os.getenv("CERT_PATH", None)
    KEY_PATH = os.getenv("KEY_PATH", None)
    
    # Punto de Venta
    PUNTO_VENTA = int(os.getenv("PUNTO_VENTA", "1"))
    
    # CUIT Nina para producción
    CUIT_NINA = "27377541621"
    
    @staticmethod
    def get_wsdl_url() -> str:
        """Retorna la URL del WSDL según el ambiente configurado"""
        if Config.WSFEV1_WSDL:
            return Config.WSFEV1_WSDL
        
        env = Config.AFIP_ENVIRONMENT.lower()
        if env in ["prod", "produccion", "production"]:
            return "https://servicios1.afip.gov.ar/wsfev1/service.asmx?WSDL"
        else:
            return "https://wswhomo.afip.gov.ar/wsfev1/service.asmx?WSDL"
    
    @staticmethod
    def get_cert_path() -> str:
        """Retorna la ruta del certificado según ambiente y CUIT"""
        if Config.CERT_PATH:
            return Config.CERT_PATH
        
        env = Config.AFIP_ENVIRONMENT.lower()
        cuit = Config.AFIP_CUIT
        
        # Producción con CUIT de Nina -> certificados de Nina
        if env in ["prod", "produccion", "production"] and cuit == Config.CUIT_NINA:
            return "./certificado-nina/certificado.pem"
        
        # Otros casos -> certificados de homologación
        return "./certificado-ultimo/certificado.pem"
    
    @staticmethod
    def get_key_path() -> str:
        """Retorna la ruta de la clave privada según ambiente y CUIT"""
        if Config.KEY_PATH:
            return Config.KEY_PATH
        
        env = Config.AFIP_ENVIRONMENT.lower()
        cuit = Config.AFIP_CUIT
        
        # Producción con CUIT de Nina -> clave de Nina
        if env in ["prod", "produccion", "production"] and cuit == Config.CUIT_NINA:
            return "./certificado-nina/private.key"
        
        # Otros casos -> clave de homologación
        return "./certificado-ultimo/private.key"
    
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
