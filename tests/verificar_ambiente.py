"""
Script para verificar la configuración del ambiente AFIP
"""
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config

def main():
    print("=" * 70)
    print("VERIFICACIÓN DE AMBIENTE AFIP")
    print("=" * 70)
    print()
    
    print(f"🏢 CUIT: {config.AFIP_CUIT}")
    
    # Detectar si es Nina
    es_nina = config.AFIP_CUIT == config.CUIT_NINA
    if es_nina:
        print(f"   👤 Nina (Producción)")
    print()
    
    ambiente = config.AFIP_ENVIRONMENT
    es_prod = ambiente.lower() in ["prod", "produccion", "production"]
    
    print(f"🌍 AMBIENTE: {ambiente.upper()}")
    if es_prod:
        print("   ⚠️  MODO PRODUCCIÓN - Facturas reales")
    else:
        print("   ✅ MODO HOMOLOGACIÓN - Facturas de prueba")
    print()
    
    wsdl_url = config.get_wsdl_url()
    print(f"🔗 WSDL: {wsdl_url}")
    print()
    
    cert_path = config.get_cert_path()
    key_path = config.get_key_path()
    
    print(f"📄 Certificado: {cert_path}")
    print(f"🔑 Clave privada: {key_path}")
    
    # Verificar que los certificados existen
    import os
    if os.path.exists(cert_path):
        print(f"   ✅ Certificado encontrado")
    else:
        print(f"   ❌ Certificado NO encontrado")
    
    if os.path.exists(key_path):
        print(f"   ✅ Clave privada encontrada")
    else:
        print(f"   ❌ Clave privada NO encontrada")
    
    print()
    
    print(f"🏪 Punto de venta: {config.PUNTO_VENTA}")
    print()
    
    print("=" * 70)
    print()
    
    if es_prod:
        print("⚠️  ATENCIÓN: Estás en modo PRODUCCIÓN")
        print("   - Las facturas que generes serán REALES")
        if es_nina:
            print(f"   - Usando CUIT de Nina: {config.CUIT_NINA}")
            print(f"   - Certificados: certificado-nina/")
        print("   - Debes tener certificados de producción válidos")
        print("   - Verifica que tu CUIT sea correcto")
    else:
        print("ℹ️  Estás en modo HOMOLOGACIÓN")
        print("   - Las facturas son solo para pruebas")
        print("   - No tienen validez fiscal")
        print("   - Puedes probar sin riesgo")
        print(f"   - Certificados: certificado-ultimo/")
    
    print()

if __name__ == "__main__":
    main()
