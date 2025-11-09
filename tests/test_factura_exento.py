"""
Script de prueba para la segunda factura (Pérez Fernando - Importe Exento)
"""
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.excel_processor import excel_processor_service
from services.facturacion import facturacion_service
import pandas as pd

def probar_factura_exento():
    """Procesa solo la segunda factura del Excel (con importe exento)"""
    
    print("="*80)
    print("PRUEBA DE FACTURACIÓN - PÉREZ FERNANDO (IMPORTE EXENTO)")
    print("="*80)
    
    archivo_excel = "facturas_mes.xlsx"
    
    try:
        # 1. Leer Excel y tomar solo la segunda fila
        df = pd.read_excel(archivo_excel)
        df_segunda = df.iloc[1:2].copy()  # Solo la segunda fila (índice 1)
        
        # Guardar en archivo temporal
        archivo_temp = "factura_temp.xlsx"
        df_segunda.to_excel(archivo_temp, index=False)
        
        # 2. Procesar Excel
        print("\n📂 Procesando Excel...")
        facturas = excel_processor_service.procesar_excel(archivo_temp)
        print(f"   ✅ {len(facturas)} factura(s) encontrada(s)")
        
        # 3. Mostrar datos de la factura
        factura = facturas[0]
        print(f"\n📋 Datos procesados de la factura:")
        print(f"\n   👤 CLIENTE:")
        print(f"      Razón Social: {factura.get('razon_social', 'N/A')}")
        print(f"      Tipo Doc: {factura.get('tipo_documento', 'No especificado')}")
        print(f"      Nro Doc: {factura['numero_documento']}")
        print(f"      Condición IVA: {factura['condicion_iva_receptor']}")
        print(f"      Domicilio: {factura.get('domicilio', 'N/A')}")
        
        print(f"\n   📅 FECHAS:")
        print(f"      Emisión: {factura.get('fecha', 'N/A')}")
        print(f"      Período Desde: {factura.get('fecha_servicio_desde', 'N/A')}")
        print(f"      Período Hasta: {factura.get('fecha_servicio_hasta', 'N/A')}")
        print(f"      Vencimiento: {factura.get('fecha_vencimiento_pago', 'N/A')}")
        
        print(f"\n   📦 PRODUCTO/SERVICIO:")
        print(f"      Concepto: {factura.get('concepto', 'No especificado')}")
        print(f"      Código: {factura.get('codigo', 'N/A')}")
        if factura.get('cantidad'):
            print(f"      Cantidad: {factura.get('cantidad')} {factura.get('unidad_medida', '')}")
        if factura.get('precio_unitario'):
            print(f"      Precio Unit: ${factura.get('precio_unitario'):.2f}")
        
        print(f"\n   💰 IMPORTES:")
        print(f"      Neto: ${factura.get('importe_neto', 0):.2f}")
        print(f"      IVA: ${factura.get('importe_iva', 0):.2f}")
        print(f"      Exento: ${factura.get('importe_exento', 0):.2f}")
        print(f"      No Gravado: ${factura.get('importe_no_gravado', 0):.2f}")
        print(f"      Tributos: ${factura.get('importe_tributos', 0):.2f}")
        print(f"      TOTAL: ${factura['importe_total']:.2f}")
        
        # 4. Crear factura en AFIP
        print(f"\n🚀 Creando factura en AFIP...")
        resultado = facturacion_service.crear_factura_b(factura)
        
        # 5. Mostrar resultado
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
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    probar_factura_exento()
