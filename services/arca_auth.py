"""
Servicio de autenticación con AFIP usando Afip SDK
"""
import os
import requests
from datetime import datetime
from typing import Dict, Optional
from config import config


class ARCAAuth:
    """Cliente para autenticación con AFIP usando Afip SDK API"""
    
    def __init__(self):
        self.cuit = config.AFIP_CUIT
        self.environment = config.AFIP_ENVIRONMENT
        self.wsid = config.AFIP_WSID
        self.sdk_url = config.AFIP_SDK_URL
        self.access_token = config.AFIP_SDK_ACCESS_TOKEN
        self.cert_path = config.get_cert_path()
        self.key_path = config.get_key_path()
        
        # Cache del token
        self._token = None
        self._sign = None
        self._expiration = None
    
    def _read_certificate(self) -> str:
        """Lee el certificado del archivo"""
        if not os.path.exists(self.cert_path):
            raise FileNotFoundError(f"Certificado no encontrado: {self.cert_path}")
        
        with open(self.cert_path, 'r') as f:
            return f.read()
    
    def _read_private_key(self) -> str:
        """Lee la clave privada del archivo"""
        if not os.path.exists(self.key_path):
            raise FileNotFoundError(f"Clave privada no encontrada: {self.key_path}")
        
        with open(self.key_path, 'r') as f:
            return f.read()
    
    def _is_token_valid(self) -> bool:
        """Verifica si el token actual es válido"""
        if not self._token or not self._expiration:
            return False
        
        # Parseamos la fecha de expiración
        try:
            expiration = datetime.fromisoformat(self._expiration.replace('Z', '+00:00'))
            now = datetime.now(expiration.tzinfo)
            # Token válido si falta más de 10 minutos para expirar
            return (expiration - now).total_seconds() > 600
        except Exception:
            return False
    
    def get_token(self, force_create: bool = False) -> Dict[str, str]:
        """
        Obtiene el token de autenticación desde Afip SDK
        
        Args:
            force_create: Si es True, fuerza la creación de un nuevo token
            
        Returns:
            Dict con token, sign y expiration
        """
        # Si tenemos un token válido y no se fuerza la creación, lo devolvemos
        if not force_create and self._is_token_valid():
            return {
                "token": self._token,
                "sign": self._sign,
                "expiration": self._expiration
            }
        
        # Obtenemos un nuevo token
        try:
            # Verificar que tengamos el access_token
            if not self.access_token:
                raise Exception("AFIP_SDK_ACCESS_TOKEN no configurado en .env")
            
            # Leemos el certificado y la clave
            cert = self._read_certificate()
            key = self._read_private_key()
            
            # Preparamos el request
            url = f"{self.sdk_url}/afip/auth"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            payload = {
                "environment": self.environment,
                "tax_id": self.cuit,
                "wsid": self.wsid,
                "force_create": force_create,
                "cert": cert,
                "key": key
            }
            
            # Hacemos el request (sin headers de autenticación, es un servicio público)
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            # Si hay un error, mostrar más detalles
            if response.status_code != 200:
                try:
                    error_data = response.json()
                    raise Exception(f"Error {response.status_code} de Afip SDK: {error_data}")
                except:
                    raise Exception(f"Error {response.status_code} de Afip SDK: {response.text}")
            
            # Parseamos la respuesta
            data = response.json()
            
            # Guardamos en cache
            self._token = data["token"]
            self._sign = data["sign"]
            self._expiration = data["expiration"]
            
            return {
                "token": self._token,
                "sign": self._sign,
                "expiration": self._expiration
            }
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Error al obtener token de Afip SDK: {str(e)}")
        except KeyError as e:
            raise Exception(f"Respuesta inválida de Afip SDK: falta el campo {str(e)}")
        except Exception as e:
            raise Exception(f"Error inesperado al obtener token: {str(e)}")
    
    def refresh_token(self) -> Dict[str, str]:
        """Fuerza la renovación del token"""
        return self.get_token(force_create=True)


# Instancia global del servicio
wsaa_service = ARCAAuth()
