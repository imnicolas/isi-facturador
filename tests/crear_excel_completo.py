"""
Script para crear Excel de facturas con todos los campos necesarios
"""
import pandas as pd
from datetime import datetime

def crear_excel_facturas_completo():
    """Crea un Excel con todos los campos para facturación mensual"""
    
    # Datos de ejemplo basados en la factura real
    data = {
        # DATOS DEL CLIENTE (RECEPTOR) - OBLIGATORIOS
        "tipo_documento": [96, 96],  # 96 = DNI, 80 = CUIT
        "numero_documento": ["95811655", "20991633"],
        "razon_social": ["LUCENA MASTANTUONO ARNELLY JOSEFINA", "PEREZ FERNANDO"],
        "condicion_iva_receptor": [5, 5],  # 5 = Consumidor Final, 1 = Resp. Inscripto
        "domicilio": ["Av. Independencia 880 11avo. Piso A", "Av. Independencia 880 4to. Piso B"],
        "email": ["", ""],
        "condicion_venta": ["Cuenta Corriente", "null"],
        
        # PERÍODO Y FECHAS
        "fecha_emision": ["01/11/2025", "08/11/2025"],
        "periodo_facturado_desde": ["01/11/2025", "08/11/2025"],
        "periodo_facturado_hasta": ["30/11/2025", "08/11/2025"],
        "fecha_vencimiento_pago": ["05/11/2025", "08/11/2025"],
        
        # CONCEPTO/PRODUCTO
        "concepto": [2, 2],  # 1 = Productos, 2 = Servicios, 3 = Ambos
        "codigo": ["", "te"],
        "producto_servicio": [
            "Alquiler mes Noviembre 2025",
            ""
        ],
        "descripcion": [
            "En concepto de alquiler del mes de Noviembre 2025. De la unidad funcional ubicada en Av. Independencia 880 11avo. Piso A CABA depositar en la Cta. Cte. De Enriqueta Mary S.A. Número: 0058019-5999-0. Por transferencia bancaria CBU número: 0070999020000058019504",
            ""
        ],
        "cantidad": [1.00, 1.00],
        "unidad_medida": ["unidades", "unidades"],
        "precio_unitario": [360400.00, 300000.00],
        "bonificacion_porcentaje": [0.00, 0.00],
        "bonificacion_importe": [0.00, 0.00],
        "alicuota_iva": ["0%", "Exento"],  # "21%", "10.5%", "0%", "Exento"
        
        # IMPORTES - OBLIGATORIOS
        "importe_neto": [360400.00, 0.00],  # Base imponible gravada
        "importe_iva": [0.00, 0.00],  # IVA (21% del neto para Resp. Inscripto, 0 para Cons. Final)
        "importe_exento": [0.00, 300000.00],  # Importe exento de IVA
        "importe_no_gravado": [0.00, 0.00],  # Importe no gravado
        "importe_tributos": [0.00, 0.00],  # Otros tributos/impuestos
        "importe_total": [360400.00, 300000.00],  # Total = neto + iva + exento + no_gravado + tributos
        
        # CONFIGURACIÓN (OPCIONAL - usa defaults del .env si no se especifica)
        "punto_venta": [2, 2],  # Punto de venta (tu caso: 00002)
        "moneda": ["PES", "PES"],  # PES = Pesos
        "cotizacion": [1.00, 1.00],  # Cotización (para PES siempre 1.00)
    }
    
    # Crear DataFrame
    df = pd.DataFrame(data)
    
    # Guardar Excel
    filename = "facturas_mes.xlsx"
    df.to_excel(filename, index=False)
    
    print(f"✅ Excel creado: {filename}")
    print(f"\n📋 Columnas incluidas:")
    for col in df.columns:
        print(f"   - {col}")
    print(f"\n💡 Para agregar más facturas, copia la fila y modifica los datos")
    print(f"💡 Los campos obligatorios son:")
    print(f"   - numero_documento")
    print(f"   - razon_social")
    print(f"   - condicion_iva_receptor")
    print(f"   - importe_neto")
    print(f"   - importe_total")

if __name__ == "__main__":
    crear_excel_facturas_completo()
