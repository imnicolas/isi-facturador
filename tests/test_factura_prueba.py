"""
Script de prueba rápida para procesar el Excel de prueba y crear una factura
"""
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.excel_processor import excel_processor_service
from services.facturacion import facturacion_service

def probar_facturacion():
    """Procesa el Excel de prueba y crea la factura"""
    
    print("="*80)
    print("PRUEBA DE FACTURACIÓN - CONSUMIDOR FINAL")
    print("="*80)
    
    archivo_excel = "facturas_prueba.xlsx"
    
    try:
        # 1. Procesar Excel
        print("\n📂 Procesando Excel...")
        facturas = excel_processor_service.procesar_excel(archivo_excel)
        print(f"   ✅ {len(facturas)} factura(s) encontrada(s)")
        
        # 2. Mostrar datos de la factura
        factura = facturas[0]
        print(f"\n📋 Datos de la factura:")
        print(f"   Tipo Doc: {factura.get('tipo_documento', 'No especificado')}")
        print(f"   Nro Doc: {factura['numero_documento']}")
        print(f"   Concepto: {factura.get('concepto', 'No especificado')}")
        print(f"   Condición IVA Receptor: {factura['condicion_iva_receptor']}")
        print(f"   Importe Neto: ${factura['importe_neto']:.2f}")
        print(f"   IVA: ${factura.get('importe_iva', 0):.2f}")
        print(f"   Total: ${factura['importe_total']:.2f}")
        
        # 3. Crear factura en AFIP
        print(f"\n🚀 Creando factura en AFIP...")
        resultado = facturacion_service.crear_factura_b(factura)
        
        # 4. Mostrar resultado
        print(f"\n{'='*80}")
        if resultado['status'] == 'success':
            print("✅ ¡FACTURA CREADA EXITOSAMENTE!")
            print(f"{'='*80}")
            print(f"   CAE: {resultado['cae']}")
            print(f"   Vencimiento CAE: {resultado['cae_vencimiento']}")
            print(f"   Número Comprobante: {resultado['numero_comprobante']}")
            print(f"   Punto Venta: {resultado['punto_venta']}")
            print(f"   Tipo Comprobante: {resultado['tipo_comprobante']}")
        else:
            print("⚠️ FACTURA CON OBSERVACIONES")
            print(f"{'='*80}")
            print(f"   Status: {resultado['status']}")
            print(f"   Error: {resultado.get('error', 'Sin descripción')}")
            if resultado.get('observaciones'):
                print(f"\n   Observaciones:")
                for obs in resultado['observaciones']:
                    print(f"      - Código {obs['codigo']}: {obs['mensaje']}")
        
        print(f"{'='*80}\n")
        
        return resultado
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}\n")
        return None


if __name__ == "__main__":
    probar_facturacion()
