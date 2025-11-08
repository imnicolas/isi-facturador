"""
Servicio para procesar archivos Excel con datos de facturación
"""
import pandas as pd
from typing import List, Dict
from datetime import datetime
import os


class ExcelProcessorService:
    """Servicio para procesar archivos Excel"""
    
    @staticmethod
    def validar_columnas_requeridas(df: pd.DataFrame) -> tuple[bool, List[str]]:
        """
        Valida que el Excel tenga las columnas requeridas
        
        Args:
            df: DataFrame de pandas
            
        Returns:
            tuple: (bool: válido, list: columnas faltantes)
        """
        columnas_requeridas = [
            "numero_documento",
            "importe_neto",
            "importe_total",
            "condicion_iva_receptor"  # OBLIGATORIO según RG 5616
        ]
        
        columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
        
        return len(columnas_faltantes) == 0, columnas_faltantes
    
    @staticmethod
    def procesar_excel(file_path: str) -> List[Dict]:
        """
        Procesa un archivo Excel y convierte las filas en datos de facturas
        
        Args:
            file_path: Ruta al archivo Excel
            
        Returns:
            list: Lista de diccionarios con datos de facturas
        """
        try:
            # Leer Excel
            df = pd.read_excel(file_path)
            
            # Validar columnas
            es_valido, columnas_faltantes = ExcelProcessorService.validar_columnas_requeridas(df)
            if not es_valido:
                raise ValueError(f"Columnas faltantes en el Excel: {', '.join(columnas_faltantes)}")
            
            # Convertir a lista de diccionarios
            facturas = []
            
            for idx, row in df.iterrows():
                factura = {
                    "numero_documento": str(row["numero_documento"]).strip(),
                    "importe_neto": float(row["importe_neto"]),
                    "importe_total": float(row["importe_total"]),
                    "condicion_iva_receptor": int(row["condicion_iva_receptor"]),  # OBLIGATORIO
                }
                
                # Campos opcionales con valores por defecto
                if "tipo_documento" in df.columns and pd.notna(row.get("tipo_documento")):
                    factura["tipo_documento"] = int(row["tipo_documento"])
                
                if "importe_iva" in df.columns and pd.notna(row.get("importe_iva")):
                    factura["importe_iva"] = float(row["importe_iva"])
                
                if "importe_exento" in df.columns and pd.notna(row.get("importe_exento")):
                    factura["importe_exento"] = float(row["importe_exento"])
                
                if "importe_no_gravado" in df.columns and pd.notna(row.get("importe_no_gravado")):
                    factura["importe_no_gravado"] = float(row["importe_no_gravado"])
                
                if "importe_tributos" in df.columns and pd.notna(row.get("importe_tributos")):
                    factura["importe_tributos"] = float(row["importe_tributos"])
                
                if "concepto" in df.columns and pd.notna(row.get("concepto")):
                    factura["concepto"] = int(row["concepto"])
                
                if "punto_venta" in df.columns and pd.notna(row.get("punto_venta")):
                    factura["punto_venta"] = int(row["punto_venta"])
                
                # Fechas (formato YYYYMMDD)
                if "fecha" in df.columns and pd.notna(row.get("fecha")):
                    fecha = row["fecha"]
                    if isinstance(fecha, pd.Timestamp):
                        factura["fecha"] = fecha.strftime("%Y%m%d")
                    else:
                        factura["fecha"] = str(fecha)
                
                if "fecha_servicio_desde" in df.columns and pd.notna(row.get("fecha_servicio_desde")):
                    fecha = row["fecha_servicio_desde"]
                    if isinstance(fecha, pd.Timestamp):
                        factura["fecha_servicio_desde"] = fecha.strftime("%Y%m%d")
                    else:
                        factura["fecha_servicio_desde"] = str(fecha)
                
                if "fecha_servicio_hasta" in df.columns and pd.notna(row.get("fecha_servicio_hasta")):
                    fecha = row["fecha_servicio_hasta"]
                    if isinstance(fecha, pd.Timestamp):
                        factura["fecha_servicio_hasta"] = fecha.strftime("%Y%m%d")
                    else:
                        factura["fecha_servicio_hasta"] = str(fecha)
                
                if "fecha_vencimiento_pago" in df.columns and pd.notna(row.get("fecha_vencimiento_pago")):
                    fecha = row["fecha_vencimiento_pago"]
                    if isinstance(fecha, pd.Timestamp):
                        factura["fecha_vencimiento_pago"] = fecha.strftime("%Y%m%d")
                    else:
                        factura["fecha_vencimiento_pago"] = str(fecha)
                
                # Moneda
                if "moneda" in df.columns and pd.notna(row.get("moneda")):
                    factura["moneda"] = str(row["moneda"])
                
                if "cotizacion" in df.columns and pd.notna(row.get("cotizacion")):
                    factura["cotizacion"] = float(row["cotizacion"])
                
                facturas.append(factura)
            
            return facturas
            
        except Exception as e:
            raise Exception(f"Error al procesar Excel: {str(e)}")
    
    @staticmethod
    def crear_excel_template(file_path: str):
        """
        Crea un archivo Excel de ejemplo con las columnas necesarias
        
        Args:
            file_path: Ruta donde guardar el archivo
        """
        # Crear DataFrame de ejemplo
        data = {
            "numero_documento": ["0", "20123456789"],
            "tipo_documento": [99, 80],  # 99 = Consumidor Final, 80 = CUIT
            "condicion_iva_receptor": [5, 1],  # 5 = Consumidor Final, 1 = Resp. Inscripto
            "concepto": [1, 2],  # 1 = Productos, 2 = Servicios
            "importe_neto": [100.00, 150000.00],
            "importe_iva": [21.00, 31500.00],
            "importe_total": [121.00, 181500.00],
            "importe_exento": [0, 0],
            "importe_no_gravado": [0, 0],
            "importe_tributos": [0, 0],
            "punto_venta": [1, 1],
            "fecha": [datetime.now().strftime("%Y%m%d"), datetime.now().strftime("%Y%m%d")],
            "fecha_servicio_desde": ["", datetime.now().strftime("%Y%m%d")],
            "fecha_servicio_hasta": ["", datetime.now().strftime("%Y%m%d")],
            "fecha_vencimiento_pago": ["", datetime.now().strftime("%Y%m%d")],
            "moneda": ["PES", "PES"],
            "moneda_cotizacion": [1, 1]
        }
        
        df = pd.DataFrame(data)
        df.to_excel(file_path, index=False)


# Instancia global del servicio
excel_processor_service = ExcelProcessorService()
