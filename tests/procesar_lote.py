"""
Script para procesar TODAS las facturas del Excel de una sola vez
"""
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.excel_processor import excel_processor_service
from services.facturacion import facturacion_service

def procesar_lote_facturas():
    """Procesa todas las facturas del Excel"""
    
    print("="*80)
    print("PROCESAMIENTO DE LOTE - TODAS LAS FACTURAS")
    print("="*80)
    
    archivo_excel = "facturas_mes.xlsx"
    
    try:
        # 1. Procesar Excel
        print(f"\n📂 Procesando Excel: {archivo_excel}")
        facturas = excel_processor_service.procesar_excel(archivo_excel)
        print(f"   ✅ {len(facturas)} factura(s) encontrada(s)\n")
        
        # 2. Procesar cada factura
        resultados = []
        for idx, factura in enumerate(facturas, 1):
            print(f"{'─'*80}")
            print(f"FACTURA {idx} de {len(facturas)}")
            print(f"{'─'*80}")
            
            # Mostrar resumen
            print(f"Cliente: {factura.get('razon_social', 'N/A')}")
            print(f"Doc: {factura.get('tipo_documento', '?')} - {factura['numero_documento']}")
            print(f"Total: ${factura['importe_total']:.2f}")
            
            # Crear en AFIP
            try:
                print(f"\n🚀 Enviando a AFIP...", end=" ")
                resultado = facturacion_service.crear_factura_b(factura)
                
                if resultado['status'] == 'success':
                    print("✅")
                    print(f"   CAE: {resultado['cae']}")
                    print(f"   Comprobante: {resultado['punto_venta']:04d}-{resultado['numero_comprobante']:08d}")
                else:
                    print("⚠️")
                    print(f"   Error: {resultado.get('error', 'Error desconocido')}")
                
                resultados.append(resultado)
                
            except Exception as e:
                print("❌")
                print(f"   Error: {str(e)}")
                resultados.append({
                    "status": "error",
                    "error": str(e),
                    "datos_factura": factura
                })
            
            print()
        
        # 3. Resumen final
        print(f"{'='*80}")
        print("RESUMEN FINAL")
        print(f"{'='*80}")
        
        exitosas = sum(1 for r in resultados if r['status'] == 'success')
        fallidas = len(resultados) - exitosas
        
        print(f"\n📊 Estadísticas:")
        print(f"   Total procesadas: {len(resultados)}")
        print(f"   ✅ Exitosas: {exitosas}")
        print(f"   ❌ Fallidas: {fallidas}")
        
        if exitosas > 0:
            print(f"\n✅ Facturas creadas:")
            for idx, resultado in enumerate(resultados, 1):
                if resultado['status'] == 'success':
                    print(f"   {idx}. CAE: {resultado['cae']} - Comp: {resultado['punto_venta']:04d}-{resultado['numero_comprobante']:08d}")
        
        if fallidas > 0:
            print(f"\n❌ Facturas con errores:")
            for idx, resultado in enumerate(resultados, 1):
                if resultado['status'] != 'success':
                    print(f"   {idx}. Error: {resultado.get('error', 'Desconocido')}")
        
        print(f"\n{'='*80}\n")
        
        return resultados
        
    except Exception as e:
        print(f"\n❌ ERROR GENERAL: {str(e)}\n")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    procesar_lote_facturas()
