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
    def _convertir_fecha(fecha) -> str:
        """
        Convierte una fecha a formato YYYYMMDD para AFIP
        
        Args:
            fecha: Puede ser pd.Timestamp, str (DD/MM/YYYY o YYYYMMDD), o datetime
            
        Returns:
            str: Fecha en formato YYYYMMDD
        """
        if pd.isna(fecha):
            return ""
        
        # Si es Timestamp de pandas o datetime
        if isinstance(fecha, (pd.Timestamp, datetime)):
            return fecha.strftime("%Y%m%d")
        
        # Si es string
        fecha_str = str(fecha).strip()
        
        # Si ya está en formato YYYYMMDD
        if len(fecha_str) == 8 and fecha_str.isdigit():
            return fecha_str
        
        # Si está en formato DD/MM/YYYY
        if "/" in fecha_str:
            try:
                dt = datetime.strptime(fecha_str, "%d/%m/%Y")
                return dt.strftime("%Y%m%d")
            except ValueError:
                pass
        
        # Si está en formato YYYY-MM-DD
        if "-" in fecha_str:
            try:
                dt = datetime.strptime(fecha_str, "%Y-%m-%d")
                return dt.strftime("%Y%m%d")
            except ValueError:
                pass
        
        # Si no se puede parsear, devolver vacío
        return ""
    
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
            "razon_social",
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
                    "razon_social": str(row["razon_social"]).strip(),
                    "importe_total": float(row["importe_total"]),
                    "condicion_iva_receptor": int(row["condicion_iva_receptor"]),  # OBLIGATORIO
                }
                
                # Leer primero TODOS los importes del Excel
                importe_neto_excel = float(row["importe_neto"]) if pd.notna(row.get("importe_neto")) else 0.00
                importe_iva_excel = float(row.get("importe_iva", 0)) if "importe_iva" in df.columns and pd.notna(row.get("importe_iva")) else 0.00
                importe_exento_excel = float(row.get("importe_exento", 0)) if "importe_exento" in df.columns and pd.notna(row.get("importe_exento")) else 0.00
                
                # Procesar alícuota IVA ANTES de asignar los importes
                # Si la alícuota es "Exento", mover importe_neto a importe_exento
                if "alicuota_iva" in df.columns and pd.notna(row.get("alicuota_iva")):
                    alicuota = str(row["alicuota_iva"]).strip().lower()
                    if alicuota in ["exento"]:
                        # Si dice "Exento", el importe_neto debe ir a importe_exento
                        if importe_neto_excel > 0 and importe_exento_excel == 0:
                            importe_exento_excel = importe_neto_excel
                            importe_neto_excel = 0.00
                            importe_iva_excel = 0.00
                
                # Asignar los importes procesados
                factura["importe_neto"] = importe_neto_excel
                factura["importe_iva"] = importe_iva_excel
                factura["importe_exento"] = importe_exento_excel
                
                # Campos opcionales con valores por defecto
                if "tipo_documento" in df.columns and pd.notna(row.get("tipo_documento")):
                    factura["tipo_documento"] = int(row["tipo_documento"])
                
                if "domicilio" in df.columns and pd.notna(row.get("domicilio")):
                    factura["domicilio"] = str(row["domicilio"]).strip()
                
                if "email" in df.columns and pd.notna(row.get("email")):
                    factura["email"] = str(row["email"]).strip()
                
                if "condicion_venta" in df.columns and pd.notna(row.get("condicion_venta")):
                    factura["condicion_venta"] = str(row["condicion_venta"]).strip()
                
                if "codigo" in df.columns and pd.notna(row.get("codigo")):
                    factura["codigo"] = str(row["codigo"]).strip()
                
                if "descripcion" in df.columns and pd.notna(row.get("descripcion")):
                    factura["descripcion"] = str(row["descripcion"]).strip()
                
                if "producto_servicio" in df.columns and pd.notna(row.get("producto_servicio")):
                    factura["producto_servicio"] = str(row["producto_servicio"]).strip()
                
                if "cantidad" in df.columns and pd.notna(row.get("cantidad")):
                    factura["cantidad"] = float(row["cantidad"])
                
                if "unidad_medida" in df.columns and pd.notna(row.get("unidad_medida")):
                    factura["unidad_medida"] = str(row["unidad_medida"]).strip()
                
                if "precio_unitario" in df.columns and pd.notna(row.get("precio_unitario")):
                    factura["precio_unitario"] = float(row["precio_unitario"])
                
                if "importe_no_gravado" in df.columns and pd.notna(row.get("importe_no_gravado")):
                    factura["importe_no_gravado"] = float(row["importe_no_gravado"])
                
                if "importe_tributos" in df.columns and pd.notna(row.get("importe_tributos")):
                    factura["importe_tributos"] = float(row["importe_tributos"])
                
                if "concepto" in df.columns and pd.notna(row.get("concepto")):
                    factura["concepto"] = int(row["concepto"])
                
                if "punto_venta" in df.columns and pd.notna(row.get("punto_venta")):
                    factura["punto_venta"] = int(row["punto_venta"])
                
                # Fechas (convertir a formato YYYYMMDD para AFIP)
                if "fecha_emision" in df.columns and pd.notna(row.get("fecha_emision")):
                    fecha = row["fecha_emision"]
                    factura["fecha"] = ExcelProcessorService._convertir_fecha(fecha)
                elif "fecha" in df.columns and pd.notna(row.get("fecha")):
                    fecha = row["fecha"]
                    factura["fecha"] = ExcelProcessorService._convertir_fecha(fecha)
                
                # Período de servicio (desde/hasta)
                if "periodo_facturado_desde" in df.columns and pd.notna(row.get("periodo_facturado_desde")):
                    fecha = row["periodo_facturado_desde"]
                    factura["fecha_servicio_desde"] = ExcelProcessorService._convertir_fecha(fecha)
                elif "fecha_servicio_desde" in df.columns and pd.notna(row.get("fecha_servicio_desde")):
                    fecha = row["fecha_servicio_desde"]
                    factura["fecha_servicio_desde"] = ExcelProcessorService._convertir_fecha(fecha)
                
                if "periodo_facturado_hasta" in df.columns and pd.notna(row.get("periodo_facturado_hasta")):
                    fecha = row["periodo_facturado_hasta"]
                    factura["fecha_servicio_hasta"] = ExcelProcessorService._convertir_fecha(fecha)
                elif "fecha_servicio_hasta" in df.columns and pd.notna(row.get("fecha_servicio_hasta")):
                    fecha = row["fecha_servicio_hasta"]
                    factura["fecha_servicio_hasta"] = ExcelProcessorService._convertir_fecha(fecha)
                
                if "fecha_vencimiento_pago" in df.columns and pd.notna(row.get("fecha_vencimiento_pago")):
                    fecha = row["fecha_vencimiento_pago"]
                    factura["fecha_vencimiento_pago"] = ExcelProcessorService._convertir_fecha(fecha)
                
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
