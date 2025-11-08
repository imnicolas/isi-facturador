"""
Script para crear archivo Excel de prueba con una sola factura
Basado en el ejemplo de facturación con Consumidor Final
"""
import pandas as pd
from datetime import datetime

# Datos de la factura de prueba
factura = {
    # Identificación del comprador (Consumidor Final)
    "tipo_documento": 99,  # 99 = Consumidor Final
    "numero_documento": 0,  # 0 para Consumidor Final
    
    # Concepto de la factura
    "concepto": 1,  # 1 = Productos (no requiere fechas de servicio)
    
    # Importes
    "importe_neto": 100.00,  # Importe gravado (sin IVA)
    "importe_iva": 21.00,    # IVA 21%
    "importe_exento": 0.00,  # Sin exentos
    "importe_no_gravado": 0.00,  # Sin no gravados
    "importe_tributos": 0.00,  # Sin tributos
    "importe_total": 121.00,  # Total = 100 + 21
    
    # Configuración
    "punto_venta": 1,
    "moneda": "PES",
    "moneda_cotizacion": 1.00,
    
    # Condición IVA del receptor (OBLIGATORIO RG 5616)
    "condicion_iva_receptor": 5,  # 5 = Consumidor Final
    
    # Fecha (formato yyyymmdd)
    "fecha": datetime.now().strftime("%Y%m%d"),
    
    # Fechas de servicio (NO requeridas para concepto 1 - Productos)
    "fecha_servicio_desde": "",  # Vacío para productos
    "fecha_servicio_hasta": "",  # Vacío para productos
    "fecha_vencimiento_pago": "",  # Vacío para productos
}

# Crear DataFrame
df = pd.DataFrame([factura])

# Guardar a Excel
archivo = "facturas_prueba.xlsx"
df.to_excel(archivo, index=False, sheet_name="Facturas")

print(f"✅ Archivo '{archivo}' creado exitosamente")
print(f"\n📋 Datos de la factura:")
print(f"   Tipo Doc: {factura['tipo_documento']} (Consumidor Final)")
print(f"   Nro Doc: {factura['numero_documento']}")
print(f"   Concepto: {factura['concepto']} (Productos)")
print(f"   Condición IVA Receptor: {factura['condicion_iva_receptor']} (Consumidor Final)")
print(f"   Importe Neto: ${factura['importe_neto']}")
print(f"   IVA: ${factura['importe_iva']}")
print(f"   Total: ${factura['importe_total']}")
print(f"\n💡 Este archivo está listo para procesar con el sistema de facturación")
