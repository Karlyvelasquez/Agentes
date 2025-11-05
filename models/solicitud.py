"""
Modelos para gestionar solicitudes de concepto ciudadano
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ConceptoCiudadano(BaseModel):
    """Modelo para solicitudes de concepto ciudadano"""
    tipo_solicitud: str = Field(..., description="Tipo de solicitud")
    nombre_solicitante: str = Field(..., description="Nombre completo del solicitante")
    documento_identidad: str = Field(..., description="Número de documento de identidad")
    correo_electronico: str = Field(..., description="Correo electrónico del solicitante")
    telefono: Optional[str] = Field(None, description="Teléfono de contacto")
    descripcion: str = Field(..., description="Descripción detallada de la solicitud")
    fecha_solicitud: datetime = Field(default_factory=datetime.now)
    estado: str = Field(default="Pendiente", description="Estado de la solicitud")


class Radicado(BaseModel):
    """Modelo para radicados generados"""
    numero_radicado: str = Field(..., description="Número único de radicado")
    fecha_radicado: datetime = Field(default_factory=datetime.now)
    solicitud: ConceptoCiudadano = Field(..., description="Solicitud asociada")
    observaciones: Optional[str] = Field(None, description="Observaciones adicionales")
    
    def to_dict(self) -> dict:
        """Convierte el radicado a diccionario"""
        return {
            "numero_radicado": self.numero_radicado,
            "fecha_radicado": self.fecha_radicado.isoformat(),
            "solicitante": {
                "nombre": self.solicitud.nombre_solicitante,
                "documento": self.solicitud.documento_identidad,
                "correo": self.solicitud.correo_electronico,
                "telefono": self.solicitud.telefono
            },
            "tipo_solicitud": self.solicitud.tipo_solicitud,
            "descripcion": self.solicitud.descripcion,
            "estado": self.solicitud.estado,
            "observaciones": self.observaciones
        }

