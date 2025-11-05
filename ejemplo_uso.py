"""
Ejemplo de uso programático del agente de radicados
"""
from agente_radicados import crear_radicado, validar_datos_solicitud

# Ejemplo de datos de solicitud
datos_solicitud = {
    "tipo_solicitud": "Consulta sobre trámites administrativos",
    "nombre_solicitante": "Juan Pérez García",
    "documento_identidad": "1234567890",
    "correo_electronico": "juan.perez@example.com",
    "telefono": "3001234567",
    "descripcion": "Necesito información sobre los requisitos para solicitar un concepto ciudadano sobre construcción de vivienda en zona rural."
}

def ejemplo_completo():
    """Ejemplo completo del proceso de creación de radicado"""
    print("=" * 60)
    print("Ejemplo de Uso - Generador de Radicados")
    print("=" * 60)
    print()
    
    # Paso 1: Validar datos
    print("Paso 1: Validando datos de la solicitud...")
    resultado_validacion = validar_datos_solicitud(datos_solicitud)
    
    if resultado_validacion["valid"]:
        print(f"✅ {resultado_validacion['mensaje']}")
        print()
        
        # Paso 2: Crear radicado
        print("Paso 2: Creando radicado...")
        resultado_radicado = crear_radicado(datos_solicitud)
        
        if resultado_radicado["success"]:
            print(f"✅ {resultado_radicado['mensaje']}")
            print()
            print("Detalles del radicado:")
            print("-" * 60)
            radicado = resultado_radicado["radicado"]
            print(f"Número de radicado: {radicado['numero_radicado']}")
            print(f"Fecha: {radicado['fecha_radicado']}")
            print(f"Solicitante: {radicado['solicitante']['nombre']}")
            print(f"Documento: {radicado['solicitante']['documento']}")
            print(f"Correo: {radicado['solicitante']['correo']}")
            print(f"Tipo de solicitud: {radicado['tipo_solicitud']}")
            print(f"Estado: {radicado['estado']}")
            print()
        else:
            print(f"❌ Error: {resultado_radicado['mensaje']}")
            print(f"   Detalle: {resultado_radicado.get('error', 'N/A')}")
    else:
        print(f"❌ {resultado_validacion['mensaje']}")
        if "campos_faltantes" in resultado_validacion:
            print(f"   Campos faltantes: {', '.join(resultado_validacion['campos_faltantes'])}")


if __name__ == "__main__":
    ejemplo_completo()

