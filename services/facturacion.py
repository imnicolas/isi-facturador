"""
Servicio de facturación con AFIP usando WSFEv1 (Web Service de Facturación Electrónica v1)
"""
from datetime import datetime
from typing import List, Dict, Optional
from zeep import Client
from zeep.transports import Transport
from requests import Session
from config import config
from services.arca_auth import wsaa_service


class FacturacionService:
    """Servicio para crear facturas usando WSFEv1 de AFIP"""
    
    def __init__(self):
        self.client = None
        self._init_client()
    
    def _init_client(self):
        """Inicializa el cliente SOAP de WSFEv1"""
        try:
            session = Session()
            session.verify = True
            transport = Transport(session=session)
            wsdl_url = config.get_wsdl_url()
            self.client = Client(wsdl=wsdl_url, transport=transport)
        except Exception as e:
            raise Exception(f"Error al inicializar cliente WSFEv1: {str(e)}")
    
    def _get_auth(self) -> dict:
        """Obtiene las credenciales de autenticación"""
        auth_data = wsaa_service.get_token()
        return {
            'Token': auth_data['token'],
            'Sign': auth_data['sign'],
            'Cuit': int(config.AFIP_CUIT)
        }
    
    def obtener_ultimo_comprobante(self, punto_venta: int, tipo_comprobante: int) -> int:
        """
        Obtiene el último número de comprobante autorizado usando FECompUltimoAutorizado
        
        Args:
            punto_venta: Punto de venta
            tipo_comprobante: Tipo de comprobante (6 para Factura B)
            
        Returns:
            int: Último número de comprobante
        """
        try:
            auth = self._get_auth()
            
            # Llamar al método FECompUltimoAutorizado
            response = self.client.service.FECompUltimoAutorizado(
                Auth=auth,
                PtoVta=punto_venta,
                CbteTipo=tipo_comprobante
            )
            
            # Verificar errores
            if hasattr(response, 'Errors') and response.Errors:
                error_msg = response.Errors.Err[0].Msg if response.Errors.Err else "Error desconocido"
                raise Exception(f"Error AFIP: {error_msg}")
            
            return response.CbteNro if hasattr(response, 'CbteNro') else 0
            
        except Exception as e:
            raise Exception(f"Error al obtener último comprobante: {str(e)}")
    
    def crear_factura_b(self, datos_factura: Dict) -> Dict:
        """
        Crea una factura tipo B usando FECAESolicitar
        
        Args:
            datos_factura: Diccionario con los datos de la factura
                Campos obligatorios:
                - numero_documento (str/int): CUIT/DNI del comprador
                - importe_total (float): Importe total del comprobante
                - importe_neto (float): Importe neto gravado
                - condicion_iva_receptor (int): Condición IVA del receptor (RG 5616)
                  Valores: 1=Resp.Inscripto, 4=Exento, 5=Cons.Final, 6=Monotributo, etc.
                
                Campos opcionales:
                - tipo_documento (int): Tipo de documento (default: CUIT)
                - punto_venta (int): Punto de venta (default: config)
                - fecha (str): Fecha formato yyyymmdd (default: hoy)
                - concepto (int): 1=Productos, 2=Servicios, 3=Ambos (default: 2)
                - importe_iva (float): Suma de IVA (default: 0)
                - importe_exento (float): Importe exento (default: 0)
                - importe_no_gravado (float): Importe no gravado (default: 0)
                - importe_tributos (float): Suma de tributos (default: 0)
                - moneda (str): Código de moneda (default: "PES")
                - moneda_cotizacion (float): Cotización (default: 1.00)
                
                Para concepto 2 o 3 (OBLIGATORIO):
                - fecha_servicio_desde (str): Fecha inicio servicio yyyymmdd
                - fecha_servicio_hasta (str): Fecha fin servicio yyyymmdd
                - fecha_vencimiento_pago (str): Fecha vencimiento pago yyyymmdd
                
                Arrays opcionales:
                - alicuotas_iva (list): [{"id": int, "base_imponible": float, "importe": float}]
                - tributos (list): [{"id": int, "descripcion": str, "base_imponible": float, 
                                    "alicuota": float, "importe": float}]
                - comprobantes_asociados (list): [{"tipo": int, "punto_venta": int, "numero": int,
                                                    "cuit": str (opcional), "fecha": str (opcional)}]
            
        Returns:
            dict: Respuesta de AFIP con CAE y detalles
            
        Raises:
            ValueError: Si los datos no cumplen las validaciones
            Exception: Si hay error en la comunicación con AFIP
        """
        try:
            # Validaciones iniciales de campos obligatorios
            if "numero_documento" not in datos_factura:
                raise ValueError("El campo 'numero_documento' es obligatorio")
            if "importe_total" not in datos_factura:
                raise ValueError("El campo 'importe_total' es obligatorio")
            if "importe_neto" not in datos_factura:
                raise ValueError("El campo 'importe_neto' es obligatorio")
            if "condicion_iva_receptor" not in datos_factura:
                raise ValueError("El campo 'condicion_iva_receptor' es obligatorio (RG 5616)")
            
            auth = self._get_auth()
            
            # Obtener próximo número de comprobante
            punto_venta = datos_factura.get("punto_venta", config.PUNTO_VENTA)
            tipo_comprobante = config.TIPO_COMPROBANTE_B
            
            ultimo_nro = self.obtener_ultimo_comprobante(punto_venta, tipo_comprobante)
            proximo_nro = ultimo_nro + 1
            
            # Formatear fechas como strings (formato yyyymmdd)
            fecha_factura = datos_factura.get("fecha", datetime.now().strftime("%Y%m%d"))
            
            # Concepto
            concepto = datos_factura.get("concepto", config.CONCEPTO_SERVICIOS)
            
            # Importes (redondeados a 2 decimales desde el inicio)
            importe_neto = round(float(datos_factura.get("importe_neto", 0)), 2)
            importe_iva = round(float(datos_factura.get("importe_iva", 0)), 2)
            importe_exento = round(float(datos_factura.get("importe_exento", 0)), 2)
            importe_no_gravado = round(float(datos_factura.get("importe_no_gravado", 0)), 2)
            importe_tributos = round(float(datos_factura.get("importe_tributos", 0)), 2)
            importe_total = round(float(datos_factura["importe_total"]), 2)
            
            # Validar que el total coincida con la suma de componentes
            suma_calculada = importe_neto + importe_iva + importe_exento + importe_no_gravado + importe_tributos
            suma_calculada = round(suma_calculada, 2)
            if abs(suma_calculada - importe_total) > 0.01:
                raise ValueError(
                    f"El importe total ({importe_total}) no coincide con la suma de componentes ({suma_calculada}). "
                    f"Debe ser: Neto gravado ({importe_neto}) + IVA ({importe_iva}) + Exento ({importe_exento}) + "
                    f"No gravado ({importe_no_gravado}) + Tributos ({importe_tributos})"
                )
            
            # Fechas de servicio (OBLIGATORIO para conceptos 2 y 3) - deben ser strings yyyymmdd
            if concepto in [config.CONCEPTO_SERVICIOS, config.CONCEPTO_PRODUCTOS_Y_SERVICIOS]:
                fecha_servicio_desde = datos_factura.get("fecha_servicio_desde", datetime.now().strftime("%Y%m%d"))
                fecha_servicio_hasta = datos_factura.get("fecha_servicio_hasta", datetime.now().strftime("%Y%m%d"))
                fecha_vencimiento_pago = datos_factura.get("fecha_vencimiento_pago", datetime.now().strftime("%Y%m%d"))
                
                # Validar que fecha_hasta no sea menor a fecha_desde
                if fecha_servicio_hasta < fecha_servicio_desde:
                    raise ValueError(f"FchServHasta ({fecha_servicio_hasta}) no puede ser menor a FchServDesde ({fecha_servicio_desde})")
                
                # Validar que fecha_vencimiento_pago sea igual o posterior a fecha_factura
                if fecha_vencimiento_pago < fecha_factura:
                    raise ValueError(f"FchVtoPago ({fecha_vencimiento_pago}) debe ser igual o posterior a la fecha del comprobante ({fecha_factura})")
            else:
                fecha_servicio_desde = None
                fecha_servicio_hasta = None
                fecha_vencimiento_pago = None
            
            # Construir el request usando los tipos SOAP de zeep explícitamente
            
            # Crear el objeto detalle usando el tipo correcto
            FECAEDetRequest = self.client.get_type('ns0:FECAEDetRequest')
            detalle = FECAEDetRequest(
                Concepto=concepto,
                DocTipo=datos_factura.get("tipo_documento", config.TIPO_DOC_CUIT),
                DocNro=int(datos_factura["numero_documento"]),
                CbteDesde=proximo_nro,
                CbteHasta=proximo_nro,
                CbteFch=fecha_factura,
                ImpTotal=importe_total,
                ImpTotConc=importe_no_gravado,  # Importe neto no gravado
                ImpNeto=importe_neto,  # Importe neto gravado
                ImpOpEx=importe_exento,  # Importe exento
                ImpIVA=importe_iva,  # Suma de importes de IVA
                ImpTrib=importe_tributos,  # Suma de importes de tributos
                MonId=datos_factura.get("moneda", "PES"),
                MonCotiz=datos_factura.get("moneda_cotizacion", 1.00)  # Para PES siempre 1.00
            )
            
            # Agregar fechas de servicio solo si el concepto lo requiere (2 o 3) - OBLIGATORIO
            if concepto in [config.CONCEPTO_SERVICIOS, config.CONCEPTO_PRODUCTOS_Y_SERVICIOS]:
                detalle.FchServDesde = fecha_servicio_desde
                detalle.FchServHasta = fecha_servicio_hasta
                detalle.FchVtoPago = fecha_vencimiento_pago
            
            # Agregar Condición IVA del receptor (OBLIGATORIO según RG 5616)
            condicion_iva_receptor = datos_factura.get("condicion_iva_receptor")
            if condicion_iva_receptor:
                detalle.CondicionIVAReceptorId = int(condicion_iva_receptor)
            else:
                raise ValueError("El campo 'condicion_iva_receptor' es obligatorio según RG 5616")
            
            # Agregar comprobantes asociados si existen
            if datos_factura.get("comprobantes_asociados"):
                CbteAsoc = self.client.get_type('ns0:CbteAsoc')
                cbtes_list = []
                for cbte_data in datos_factura["comprobantes_asociados"]:
                    cbte_asoc = CbteAsoc(
                        Tipo=int(cbte_data['tipo']),
                        PtoVta=int(cbte_data['punto_venta']),
                        Nro=int(cbte_data['numero'])
                    )
                    # Campos opcionales
                    if cbte_data.get('cuit'):
                        cbte_asoc.Cuit = str(cbte_data['cuit'])
                    if cbte_data.get('fecha'):
                        cbte_asoc.CbteFch = str(cbte_data['fecha'])
                    cbtes_list.append(cbte_asoc)
                detalle.CbtesAsoc = {'CbteAsoc': cbtes_list}
            
            # Agregar IVA (OBLIGATORIO si importe_neto > 0, incluso para tipo B con Cons. Final)
            if importe_neto > 0:
                AlicIva = self.client.get_type('ns0:AlicIva')
                iva_items = []
                
                # Si se proporciona desglose de IVA, usarlo
                if datos_factura.get("alicuotas_iva"):
                    for iva_data in datos_factura["alicuotas_iva"]:
                        iva_item = AlicIva(
                            Id=int(iva_data['id']),  # Ej: 5 para 21%, 4 para 10.5%
                            BaseImp=round(float(iva_data['base_imponible']), 2),
                            Importe=round(float(iva_data['importe']), 2)
                        )
                        iva_items.append(iva_item)
                else:
                    # Si hay IVA, usar alícuota 21%
                    if importe_iva > 0:
                        iva_item = AlicIva(
                            Id=5,  # 21%
                            BaseImp=importe_neto,
                            Importe=importe_iva
                        )
                        iva_items.append(iva_item)
                    else:
                        # Si no hay IVA (Consumidor Final), usar alícuota 3 (0%)
                        iva_item = AlicIva(
                            Id=3,  # 0%
                            BaseImp=importe_neto,
                            Importe=0.00
                        )
                        iva_items.append(iva_item)
                
                # Crear el contenedor de IVA
                detalle.Iva = {'AlicIva': iva_items}
            
            # Agregar tributos si corresponde
            if datos_factura.get("tributos") and len(datos_factura["tributos"]) > 0:
                Tributo = self.client.get_type('ns0:Tributo')
                tributos_list = []
                for tributo_data in datos_factura["tributos"]:
                    tributo = Tributo(
                        Id=int(tributo_data['id']),
                        BaseImp=round(float(tributo_data['base_imponible']), 2),
                        Alic=round(float(tributo_data['alicuota']), 2),
                        Importe=round(float(tributo_data['importe']), 2)
                    )
                    # Desc es opcional
                    if tributo_data.get('descripcion'):
                        tributo.Desc = str(tributo_data['descripcion'])
                    tributos_list.append(tributo)
                # El array Tributos necesita estar en un contenedor
                detalle.Tributos = {'Tributo': tributos_list}
            
            # Crear la cabecera usando el tipo correcto
            FECAECabRequest = self.client.get_type('ns0:FECAECabRequest')
            cabecera = FECAECabRequest(
                CantReg=1,
                PtoVta=punto_venta,
                CbteTipo=tipo_comprobante
            )
            
            # Crear el request completo
            FECAERequest = self.client.get_type('ns0:FECAERequest')
            
            fe_cae_req = FECAERequest(
                FeCabReq=cabecera,
                FeDetReq={'FECAEDetRequest': [detalle]}
            )
            
            # Debug: imprimir la estructura del request
            print(f"\n🔍 DEBUG - Estructura del request:")
            print(f"   CantReg en cabecera: {cabecera.CantReg}")
            print(f"   PtoVta: {cabecera.PtoVta}")
            print(f"   CbteTipo: {cabecera.CbteTipo}")
            print(f"   Tipo FeDetReq: {type(fe_cae_req.FeDetReq)}")
            print(f"   Concepto: {detalle.Concepto}")
            print(f"   DocTipo: {detalle.DocTipo}")
            print(f"   DocNro: {detalle.DocNro}")
            print(f"   CbteDesde-Hasta: {detalle.CbteDesde}-{detalle.CbteHasta}")
            print(f"   CbteFch: {detalle.CbteFch}")
            print(f"   ImpTotal: {detalle.ImpTotal}")
            print(f"   ImpTotConc (no gravado): {detalle.ImpTotConc}")
            print(f"   ImpNeto (gravado): {detalle.ImpNeto}")
            print(f"   ImpOpEx (exento): {detalle.ImpOpEx}")
            print(f"   ImpIVA: {detalle.ImpIVA}")
            print(f"   ImpTrib: {detalle.ImpTrib}")
            print(f"   MonId: {detalle.MonId}")
            print(f"   MonCotiz: {detalle.MonCotiz}")
            if hasattr(detalle, 'CondicionIVAReceptorId'):
                print(f"   CondicionIVAReceptorId: {detalle.CondicionIVAReceptorId}")
            if hasattr(detalle, 'FchServDesde'):
                print(f"   FchServDesde: {detalle.FchServDesde}")
                print(f"   FchServHasta: {detalle.FchServHasta}")
                print(f"   FchVtoPago: {detalle.FchVtoPago}")
            if hasattr(detalle, 'Iva') and detalle.Iva:
                print(f"   IVA - Cantidad de alícuotas: {len(detalle.Iva.get('AlicIva', []))}")
            if hasattr(detalle, 'Tributos') and detalle.Tributos:
                print(f"   Tributos - Cantidad: {len(detalle.Tributos.get('Tributo', []))}")
            print()
            
            # Llamar al web service FECAESolicitar
            response = self.client.service.FECAESolicitar(
                Auth=auth,
                FeCAEReq=fe_cae_req
            )
            
            # Debug: imprimir la respuesta completa
            print(f"\n📥 DEBUG - Respuesta de AFIP:")
            print(f"   Response type: {type(response)}")
            if hasattr(response, 'FeCabResp'):
                print(f"   Cabecera - Resultado: {response.FeCabResp.Resultado if hasattr(response.FeCabResp, 'Resultado') else 'N/A'}")
                print(f"   Cabecera - CantReg: {response.FeCabResp.CantReg if hasattr(response.FeCabResp, 'CantReg') else 'N/A'}")
            if hasattr(response, 'Errors') and response.Errors:
                print(f"   ⚠️ Errores encontrados:")
                if hasattr(response.Errors, 'Err'):
                    for err in response.Errors.Err:
                        print(f"      - Código {err.Code}: {err.Msg}")
            if hasattr(response, 'Events') and response.Events:
                print(f"   ℹ️ Eventos:")
                if hasattr(response.Events, 'Evt'):
                    for evt in response.Events.Evt:
                        print(f"      - Código {evt.Code}: {evt.Msg}")
            print()
            
            # Verificar errores generales
            if hasattr(response, 'Errors') and response.Errors:
                error_msg = response.Errors.Err[0].Msg if response.Errors.Err else "Error desconocido"
                raise Exception(f"Error AFIP: {error_msg}")
            
            # Extraer resultado del detalle
            if hasattr(response, 'FeDetResp') and response.FeDetResp and hasattr(response.FeDetResp, 'FECAEDetResponse'):
                det_response = response.FeDetResp.FECAEDetResponse[0]
                
                # Debug: imprimir detalles de la respuesta
                print(f"📋 DEBUG - Detalle de respuesta:")
                print(f"   Resultado: {det_response.Resultado if hasattr(det_response, 'Resultado') else 'N/A'}")
                print(f"   CAE: {det_response.CAE if hasattr(det_response, 'CAE') else 'N/A'}")
                print(f"   CAE Vencimiento: {det_response.CAEFchVto if hasattr(det_response, 'CAEFchVto') else 'N/A'}")
                
                # Construir mensaje de error si hay observaciones
                error_msg = None
                if hasattr(det_response, 'Observaciones') and det_response.Observaciones:
                    obs_msgs = []
                    if hasattr(det_response.Observaciones, 'Obs'):
                        for obs in det_response.Observaciones.Obs:
                            obs_msgs.append(f"Código {obs.Code}: {obs.Msg}")
                            print(f"   ⚠️ Observación - {obs_msgs[-1]}")
                    error_msg = " | ".join(obs_msgs) if obs_msgs else None
                
                print()
                
                resultado = {
                    "status": "success" if det_response.Resultado == 'A' else "error",
                    "numero_comprobante": proximo_nro,
                    "punto_venta": punto_venta,
                    "tipo_comprobante": tipo_comprobante,
                    "cae": det_response.CAE if hasattr(det_response, 'CAE') else None,
                    "cae_vencimiento": det_response.CAEFchVto if hasattr(det_response, 'CAEFchVto') else None,
                    "error": error_msg,
                    "datos_cliente": {
                        "tipo_documento": datos_factura.get("tipo_documento", config.TIPO_DOC_CUIT),
                        "numero_documento": datos_factura["numero_documento"]
                    }
                }
                
                # Agregar observaciones si las hay
                if hasattr(det_response, 'Observaciones') and det_response.Observaciones:
                    observaciones = []
                    if hasattr(det_response.Observaciones, 'Obs'):
                        for obs in det_response.Observaciones.Obs:
                            observaciones.append({
                                "codigo": obs.Code if hasattr(obs, 'Code') else None,
                                "mensaje": obs.Msg if hasattr(obs, 'Msg') else None
                            })
                    resultado["observaciones"] = observaciones
                
                return resultado
            else:
                raise Exception("Respuesta inválida de AFIP")
                
        except Exception as e:
            raise Exception(f"Error al crear factura: {str(e)}")
    
    def facturar_lote(self, facturas: List[Dict]) -> List[Dict]:
        """
        Procesa un lote de facturas
        
        Args:
            facturas: Lista de diccionarios con datos de facturas
            
        Returns:
            list: Lista de resultados de cada factura
        """
        resultados = []
        
        for idx, factura in enumerate(facturas):
            try:
                resultado = self.crear_factura_b(factura)
                resultado["fila_excel"] = idx + 2  # +2 porque excel empieza en 1 y tiene header
                resultados.append(resultado)
            except Exception as e:
                resultados.append({
                    "status": "error",
                    "fila_excel": idx + 2,
                    "error": str(e),
                    "datos_factura": factura
                })
        
        return resultados


# Instancia global del servicio
facturacion_service = FacturacionService()
