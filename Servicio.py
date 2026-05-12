"""
Servicio.py - Módulo de gestión de servicios para Software FJ
Descripción: Clase abstracta Servicio y tres especializaciones con polimorfismo.
"""

import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, List

from Excepciones import (
    ServicioNoDisponibleError,
    ParametroServicioInvalidoError,
    CapacidadExcedidaError,
    CalculoError,
    DescuentoInvalidoError,
    ImpuestoInvalidoError,
    SistemaError
)
from Logger import logger


# ── Clase Abstracta Servicio ────────────────────────────────────────────────

class Servicio(ABC):
    """
    Clase abstracta que representa un servicio ofrecido por Software FJ.
    Define la interfaz común y el comportamiento base de todos los servicios.
    """

    # Tasa de IVA por defecto en Colombia
    IVA_DEFECTO = 19.0

    def __init__(self, nombre: str, descripcion: str,
                 precio_base: float, disponible: bool = True):
        try:
            self._id: str = str(uuid.uuid4())[:8].upper()
            self._fecha_creacion: datetime = datetime.now()
            self._disponible: bool = disponible
            self._nombre: str = ""
            self._descripcion: str = ""
            self._precio_base: float = 0.0
            self._usos: int = 0

            self.nombre = nombre
            self.descripcion = descripcion
            self.precio_base = precio_base

            logger.exito("Servicio", f"Servicio creado: {self._nombre} ({self._id})")

        except (ParametroServicioInvalidoError, ServicioNoDisponibleError):
            raise
        except Exception as e:
            raise SistemaError("Servicio.__init__", str(e)) from e

    # ── Propiedades ─────────────────────────────────────────────────────────

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str):
        if not valor or not isinstance(valor, str) or len(valor.strip()) < 3:
            raise ParametroServicioInvalidoError(
                "nombre", valor, "Mínimo 3 caracteres"
            )
        self._nombre = valor.strip()

    @property
    def descripcion(self) -> str:
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor: str):
        self._descripcion = valor.strip() if valor else ""

    @property
    def precio_base(self) -> float:
        return self._precio_base

    @precio_base.setter
    def precio_base(self, valor):
        try:
            v = float(valor)
            if v <= 0:
                raise ParametroServicioInvalidoError(
                    "precio_base", valor, "Debe ser mayor que cero"
                )
            self._precio_base = v
        except (ValueError, TypeError):
            raise ParametroServicioInvalidoError(
                "precio_base", valor, "Debe ser un número válido"
            )

    @property
    def disponible(self) -> bool:
        return self._disponible

    @disponible.setter
    def disponible(self, valor: bool):
        self._disponible = bool(valor)

    @property
    def usos(self) -> int:
        return self._usos

    # ── Métodos Abstractos ──────────────────────────────────────────────────

    @abstractmethod
    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        """Calcula el costo del servicio según su duración y parámetros."""
        pass

    @abstractmethod
    def describir(self) -> str:
        """Retorna una descripción detallada del servicio."""
        pass

    @abstractmethod
    def validar_parametros(self, **kwargs) -> bool:
        """Valida los parámetros específicos del servicio."""
        pass

    @abstractmethod
    def tipo_servicio(self) -> str:
        """Retorna el tipo de servicio."""
        pass

    # ── Métodos Concretos con Sobrecarga Simulada ───────────────────────────

    def calcular_costo_con_iva(self, duracion_horas: float,
                                tasa_iva: float = None, **kwargs) -> dict:
        """
        Sobrecarga: calcula costo con IVA.
        Retorna dict con desglose: subtotal, iva, total.
        """
        try:
            if tasa_iva is None:
                tasa_iva = self.IVA_DEFECTO
            if tasa_iva < 0:
                raise ImpuestoInvalidoError(tasa_iva)

            subtotal = self.calcular_costo(duracion_horas, **kwargs)
            iva_valor = subtotal * (tasa_iva / 100)
            total = subtotal + iva_valor

            return {
                "subtotal": round(subtotal, 2),
                "tasa_iva": tasa_iva,
                "iva": round(iva_valor, 2),
                "total": round(total, 2)
            }
        except ImpuestoInvalidoError:
            raise
        except Exception as e:
            raise CalculoError(f"calcular_costo_con_iva: {e}") from e

    def calcular_costo_con_descuento(self, duracion_horas: float,
                                      descuento: float = 0.0,
                                      tasa_iva: float = None, **kwargs) -> dict:
        """
        Sobrecarga: calcula costo con descuento e IVA.
        Retorna dict completo con todos los componentes del precio.
        """
        try:
            if not (0 <= descuento <= 100):
                raise DescuentoInvalidoError(descuento)

            resultado = self.calcular_costo_con_iva(duracion_horas, tasa_iva, **kwargs)
            subtotal = resultado["subtotal"]
            descuento_valor = subtotal * (descuento / 100)
            subtotal_descuento = subtotal - descuento_valor

            if tasa_iva is None:
                tasa_iva = self.IVA_DEFECTO
            iva_valor = subtotal_descuento * (tasa_iva / 100)
            total_final = subtotal_descuento + iva_valor

            return {
                "subtotal_bruto": round(subtotal, 2),
                "descuento_pct": descuento,
                "descuento_valor": round(descuento_valor, 2),
                "subtotal_neto": round(subtotal_descuento, 2),
                "tasa_iva": tasa_iva,
                "iva": round(iva_valor, 2),
                "total": round(total_final, 2)
            }
        except (DescuentoInvalidoError, ImpuestoInvalidoError, CalculoError):
            raise
        except Exception as e:
            raise CalculoError(f"calcular_costo_con_descuento: {e}") from e

    def registrar_uso(self):
        """Incrementa el contador de usos del servicio."""
        self._usos += 1

    def verificar_disponibilidad(self):
        """Verifica que el servicio esté disponible."""
        if not self._disponible:
            raise ServicioNoDisponibleError(
                self._nombre, "El servicio está marcado como no disponible"
            )

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "tipo": self.tipo_servicio(),
            "nombre": self._nombre,
            "descripcion": self._descripcion,
            "precio_base": self._precio_base,
            "disponible": self._disponible,
            "usos": self._usos,
            "fecha_creacion": self._fecha_creacion.strftime("%Y-%m-%d %H:%M")
        }

    def __str__(self):
        estado = "✓" if self._disponible else "✗"
        return f"[{self._id}] {estado} {self._nombre} — ${self._precio_base:,.0f}/h"


# ── Servicio 1: Reserva de Sala ─────────────────────────────────────────────

class ReservaSala(Servicio):
    """
    Servicio de reserva de salas de reuniones/conferencias.
    Precio varía según capacidad y equipamiento incluido.
    """

    CAPACIDADES_VALIDAS = {
        "pequeña": (4, 1.0),      # (personas, multiplicador)
        "mediana": (10, 1.5),
        "grande": (20, 2.0),
        "auditorio": (50, 3.0)
    }

    def __init__(self, nombre: str, capacidad: str = "mediana",
                 con_proyector: bool = False, con_videoconferencia: bool = False):
        try:
            precio = 80_000.0  # COP por hora

            if capacidad.lower() not in self.CAPACIDADES_VALIDAS:
                raise ParametroServicioInvalidoError(
                    "capacidad", capacidad,
                    f"Opciones: {', '.join(self.CAPACIDADES_VALIDAS.keys())}"
                )

            super().__init__(
                nombre=nombre,
                descripcion=f"Sala {capacidad} para reuniones y conferencias",
                precio_base=precio
            )

            self._capacidad: str = capacidad.lower()
            self._con_proyector: bool = con_proyector
            self._con_videoconferencia: bool = con_videoconferencia
            self._max_personas: int = self.CAPACIDADES_VALIDAS[self._capacidad][0]

        except ParametroServicioInvalidoError:
            raise
        except Exception as e:
            raise SistemaError("ReservaSala.__init__", str(e)) from e

    @property
    def capacidad(self) -> str:
        return self._capacidad

    @property
    def max_personas(self) -> int:
        return self._max_personas

    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        """
        Costo = precio_base × multiplicador_capacidad × horas + extras.
        kwargs: num_personas (int), extra_equipos (bool)
        """
        try:
            if duracion_horas <= 0:
                raise ParametroServicioInvalidoError(
                    "duracion_horas", duracion_horas, "Debe ser mayor a 0"
                )

            num_personas = kwargs.get("num_personas", 1)
            if num_personas > self._max_personas:
                raise CapacidadExcedidaError(self._nombre, self._max_personas, num_personas)

            _, multiplicador = self.CAPACIDADES_VALIDAS[self._capacidad]
            costo = self._precio_base * multiplicador * duracion_horas

            # Extras
            if self._con_proyector:
                costo += 20_000 * duracion_horas
            if self._con_videoconferencia:
                costo += 35_000 * duracion_horas

            return round(costo, 2)

        except (ParametroServicioInvalidoError, CapacidadExcedidaError):
            raise
        except Exception as e:
            raise CalculoError(f"ReservaSala.calcular_costo: {e}") from e

    def describir(self) -> str:
        extras = []
        if self._con_proyector:
            extras.append("Proyector")
        if self._con_videoconferencia:
            extras.append("Videoconferencia")
        extras_str = f" | Equipos: {', '.join(extras)}" if extras else ""
        return (
            f"🏢 SALA — {self._nombre} [{self._id}]\n"
            f"   Capacidad: {self._capacidad} ({self._max_personas} personas){extras_str}\n"
            f"   Precio base: ${self._precio_base:,.0f}/hora | Usos: {self._usos}"
        )

    def validar_parametros(self, **kwargs) -> bool:
        num_personas = kwargs.get("num_personas", 1)
        duracion = kwargs.get("duracion_horas", 1)
        return (
            isinstance(num_personas, int) and 1 <= num_personas <= self._max_personas
            and isinstance(duracion, (int, float)) and duracion > 0
        )

    def tipo_servicio(self) -> str:
        return "Reserva de Sala"


# ── Servicio 2: Alquiler de Equipos ─────────────────────────────────────────

class AlquilerEquipo(Servicio):
    """
    Servicio de alquiler de equipos tecnológicos.
    Precio varía según el tipo de equipo y la cantidad.
    """

    EQUIPOS_DISPONIBLES = {
        "laptop":       85_000,
        "proyector":    50_000,
        "camara":       70_000,
        "impresora":    40_000,
        "servidor":    150_000,
        "tablet":       45_000
    }

    def __init__(self, nombre: str, tipo_equipo: str, stock: int = 5):
        try:
            tipo_eq = tipo_equipo.lower().strip()
            if tipo_eq not in self.EQUIPOS_DISPONIBLES:
                raise ParametroServicioInvalidoError(
                    "tipo_equipo", tipo_equipo,
                    f"Opciones: {', '.join(self.EQUIPOS_DISPONIBLES.keys())}"
                )
            if stock < 1:
                raise ParametroServicioInvalidoError(
                    "stock", stock, "El stock debe ser al menos 1"
                )

            precio = self.EQUIPOS_DISPONIBLES[tipo_eq]
            super().__init__(
                nombre=nombre,
                descripcion=f"Alquiler de {tipo_eq} — stock disponible: {stock}",
                precio_base=precio
            )
            self._tipo_equipo: str = tipo_eq
            self._stock: int = stock
            self._stock_inicial: int = stock

        except ParametroServicioInvalidoError:
            raise
        except Exception as e:
            raise SistemaError("AlquilerEquipo.__init__", str(e)) from e

    @property
    def tipo_equipo(self) -> str:
        return self._tipo_equipo

    @property
    def stock(self) -> int:
        return self._stock

    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        """
        Costo = precio_base × horas × cantidad.
        kwargs: cantidad (int), seguro (bool)
        """
        try:
            if duracion_horas <= 0:
                raise ParametroServicioInvalidoError(
                    "duracion_horas", duracion_horas, "Debe ser mayor a 0"
                )

            cantidad = kwargs.get("cantidad", 1)
            if not isinstance(cantidad, int) or cantidad < 1:
                raise ParametroServicioInvalidoError(
                    "cantidad", cantidad, "Debe ser un entero positivo"
                )
            if cantidad > self._stock:
                raise CapacidadExcedidaError(self._nombre, self._stock, cantidad)

            costo = self._precio_base * duracion_horas * cantidad
            if kwargs.get("seguro", False):
                costo += costo * 0.05  # 5% seguro

            return round(costo, 2)

        except (ParametroServicioInvalidoError, CapacidadExcedidaError):
            raise
        except Exception as e:
            raise CalculoError(f"AlquilerEquipo.calcular_costo: {e}") from e

    def reservar_stock(self, cantidad: int):
        """Reduce el stock disponible."""
        if cantidad > self._stock:
            raise CapacidadExcedidaError(self._nombre, self._stock, cantidad)
        self._stock -= cantidad

    def liberar_stock(self, cantidad: int):
        """Libera stock al cancelar una reserva."""
        self._stock = min(self._stock + cantidad, self._stock_inicial)

    def describir(self) -> str:
        return (
            f"💻 EQUIPO — {self._nombre} [{self._id}]\n"
            f"   Tipo: {self._tipo_equipo} | Stock: {self._stock}/{self._stock_inicial}\n"
            f"   Precio base: ${self._precio_base:,.0f}/hora | Usos: {self._usos}"
        )

    def validar_parametros(self, **kwargs) -> bool:
        cantidad = kwargs.get("cantidad", 1)
        duracion = kwargs.get("duracion_horas", 1)
        return (
            isinstance(cantidad, int) and 1 <= cantidad <= self._stock
            and isinstance(duracion, (int, float)) and duracion > 0
        )

    def tipo_servicio(self) -> str:
        return "Alquiler de Equipo"


# ── Servicio 3: Asesoría Especializada ──────────────────────────────────────

class AsesoriaEspecializada(Servicio):
    """
    Servicio de asesoría técnica o empresarial especializada.
    Precio premium según la especialidad y nivel del asesor.
    """

    ESPECIALIDADES = {
        "juridico":     200_000,
        "financiero":   180_000,
        "tecnologico":  220_000,
        "marketing":    160_000,
        "rrhh":         150_000,
        "estrategico":  250_000
    }

    NIVELES = {"junior": 1.0, "senior": 1.5, "experto": 2.0}

    def __init__(self, nombre: str, especialidad: str,
                 nivel_asesor: str = "senior", modalidad: str = "presencial"):
        try:
            espec = especialidad.lower().strip()
            nivel = nivel_asesor.lower().strip()
            modal = modalidad.lower().strip()

            if espec not in self.ESPECIALIDADES:
                raise ParametroServicioInvalidoError(
                    "especialidad", especialidad,
                    f"Opciones: {', '.join(self.ESPECIALIDADES.keys())}"
                )
            if nivel not in self.NIVELES:
                raise ParametroServicioInvalidoError(
                    "nivel_asesor", nivel_asesor,
                    f"Opciones: {', '.join(self.NIVELES.keys())}"
                )
            if modal not in {"presencial", "virtual", "hibrido"}:
                raise ParametroServicioInvalidoError(
                    "modalidad", modalidad,
                    "Opciones: presencial, virtual, hibrido"
                )

            precio = self.ESPECIALIDADES[espec] * self.NIVELES[nivel]
            super().__init__(
                nombre=nombre,
                descripcion=f"Asesoría {espec} — Nivel {nivel} — Modalidad {modal}",
                precio_base=precio
            )
            self._especialidad: str = espec
            self._nivel_asesor: str = nivel
            self._modalidad: str = modal
            self._sesiones_min: int = 1

        except ParametroServicioInvalidoError:
            raise
        except Exception as e:
            raise SistemaError("AsesoriaEspecializada.__init__", str(e)) from e

    @property
    def especialidad(self) -> str:
        return self._especialidad

    @property
    def nivel_asesor(self) -> str:
        return self._nivel_asesor

    @property
    def modalidad(self) -> str:
        return self._modalidad

    def calcular_costo(self, duracion_horas: float, **kwargs) -> float:
        """
        Costo = precio_base × horas + recargo_urgencia.
        kwargs: urgente (bool), num_participantes (int)
        """
        try:
            if duracion_horas < 0.5:
                raise ParametroServicioInvalidoError(
                    "duracion_horas", duracion_horas,
                    "Mínimo 0.5 horas para asesorías"
                )

            costo = self._precio_base * duracion_horas

            # Recargo por urgencia
            if kwargs.get("urgente", False):
                costo *= 1.30  # 30% recargo urgencia

            # Recargo por múltiples participantes (>3)
            num_part = kwargs.get("num_participantes", 1)
            if num_part > 3:
                costo += (num_part - 3) * 30_000

            # Descuento modalidad virtual
            if self._modalidad == "virtual":
                costo *= 0.90  # 10% descuento virtual

            return round(costo, 2)

        except ParametroServicioInvalidoError:
            raise
        except Exception as e:
            raise CalculoError(f"AsesoriaEspecializada.calcular_costo: {e}") from e

    def describir(self) -> str:
        return (
            f"🎓 ASESORÍA — {self._nombre} [{self._id}]\n"
            f"   Especialidad: {self._especialidad} | Nivel: {self._nivel_asesor} | "
            f"Modalidad: {self._modalidad}\n"
            f"   Precio base: ${self._precio_base:,.0f}/hora | Usos: {self._usos}"
        )

    def validar_parametros(self, **kwargs) -> bool:
        duracion = kwargs.get("duracion_horas", 1)
        return isinstance(duracion, (int, float)) and duracion >= 0.5

    def tipo_servicio(self) -> str:
        return "Asesoría Especializada"


# ── Gestor de Servicios ─────────────────────────────────────────────────────

class GestorServicios:
    """Gestiona la colección de servicios del sistema sin base de datos."""

    def __init__(self):
        self._servicios: List[Servicio] = []
        logger.info("GestorServicios", "Gestor de servicios inicializado")

    def registrar(self, servicio: Servicio) -> Servicio:
        """Registra un servicio en el sistema."""
        try:
            if not isinstance(servicio, Servicio):
                raise SistemaError("GestorServicios.registrar", "Objeto no es un Servicio válido")
            self._servicios.append(servicio)
            logger.operacion("REGISTRAR_SERVICIO", {
                "id": servicio.id, "nombre": servicio.nombre, "tipo": servicio.tipo_servicio()
            })
            return servicio
        except SistemaError:
            raise

    def buscar_por_id(self, id_servicio: str) -> Servicio:
        """Busca un servicio por su ID."""
        from Excepciones import ServicioNoEncontradoError
        for s in self._servicios:
            if s.id == id_servicio.upper():
                return s
        raise ServicioNoEncontradoError(id_servicio)

    def listar(self, solo_disponibles: bool = False) -> List[Servicio]:
        """Lista servicios, opcionalmente solo los disponibles."""
        if solo_disponibles:
            return [s for s in self._servicios if s.disponible]
        return list(self._servicios)

    def listar_por_tipo(self, tipo: str) -> List[Servicio]:
        """Lista servicios por tipo."""
        return [s for s in self._servicios if s.tipo_servicio() == tipo]

    def total(self) -> int:
        return len(self._servicios)
