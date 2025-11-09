"""
Script para cambiar entre ambientes de homologación y producción
"""
import os
from pathlib import Path

def leer_env():
    """Lee el archivo .env y retorna un diccionario"""
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ Archivo .env no encontrado")
        return None
    
    env_vars = {}
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
    
    return env_vars

def escribir_env(env_vars):
    """Escribe las variables al archivo .env"""
    env_path = Path(".env")
    
    # Leer el archivo completo para mantener comentarios
    with open(env_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Actualizar las líneas que contienen las variables
    with open(env_path, 'w', encoding='utf-8') as f:
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith('#') and '=' in stripped:
                key = stripped.split('=', 1)[0].strip()
                if key in env_vars:
                    f.write(f"{key}={env_vars[key]}\n")
                else:
                    f.write(line)
            else:
                f.write(line)

def mostrar_estado_actual():
    """Muestra el estado actual del ambiente"""
    env_vars = leer_env()
    if not env_vars:
        return
    
    print("\n" + "="*70)
    print("ESTADO ACTUAL")
    print("="*70)
    print(f"CUIT: {env_vars.get('AFIP_CUIT', 'No configurado')}")
    print(f"Ambiente: {env_vars.get('AFIP_ENVIRONMENT', 'No configurado')}")
    print(f"Punto de Venta: {env_vars.get('PUNTO_VENTA', 'No configurado')}")
    print("="*70 + "\n")

def cambiar_a_homologacion():
    """Cambia al ambiente de homologación"""
    env_vars = leer_env()
    if not env_vars:
        return
    
    env_vars['AFIP_CUIT'] = '20374319559'
    env_vars['AFIP_ENVIRONMENT'] = 'dev'
    env_vars['PUNTO_VENTA'] = '1'
    
    escribir_env(env_vars)
    
    print("\n✅ Cambio a HOMOLOGACIÓN exitoso")
    print("   CUIT: 20374319559")
    print("   Ambiente: dev")
    print("   Certificados: certificado-ultimo/")
    print("   Punto de Venta: 1")
    print()

def cambiar_a_produccion():
    """Cambia al ambiente de producción con Nina"""
    env_vars = leer_env()
    if not env_vars:
        return
    
    env_vars['AFIP_CUIT'] = '27377541621'
    env_vars['AFIP_ENVIRONMENT'] = 'prod'
    env_vars['PUNTO_VENTA'] = '2'
    
    escribir_env(env_vars)
    
    print("\n⚠️  Cambio a PRODUCCIÓN exitoso")
    print("   CUIT Nina: 27377541621")
    print("   Ambiente: prod")
    print("   Certificados: certificado-nina/")
    print("   Punto de Venta: 2")
    print("\n⚠️  ATENCIÓN: Ahora las facturas serán REALES")
    print()

def main():
    """Menú principal"""
    print("\n" + "="*70)
    print("CAMBIO DE AMBIENTE - FACTURACIÓN AFIP")
    print("="*70)
    
    mostrar_estado_actual()
    
    print("Selecciona el ambiente:")
    print("1. Homologación (dev) - Facturas de prueba")
    print("2. Producción (prod) - Facturas reales con Nina")
    print("3. Ver estado actual")
    print("4. Salir")
    print()
    
    opcion = input("Opción (1-4): ").strip()
    
    if opcion == '1':
        confirmar = input("\n¿Confirmas el cambio a HOMOLOGACIÓN? (s/n): ").strip().lower()
        if confirmar == 's':
            cambiar_a_homologacion()
        else:
            print("\n❌ Operación cancelada\n")
    
    elif opcion == '2':
        print("\n⚠️  ATENCIÓN: Vas a cambiar a PRODUCCIÓN")
        print("   Las facturas generadas serán REALES y tendrán validez fiscal")
        confirmar = input("\n¿Confirmas el cambio a PRODUCCIÓN? (s/n): ").strip().lower()
        if confirmar == 's':
            cambiar_a_produccion()
        else:
            print("\n❌ Operación cancelada\n")
    
    elif opcion == '3':
        mostrar_estado_actual()
    
    elif opcion == '4':
        print("\nSaliendo...\n")
    
    else:
        print("\n❌ Opción inválida\n")

if __name__ == "__main__":
    main()
