"""
Reserva.py - Módulo de gestión de reservas para Software FJ
Descripción: Clase Reserva con estados, confirmación, cancelación
             y procesamiento con manejo avanzado de excepciones.
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional, List, Dict

from Excepciones import (
    ReservaNoEncontradaError,
    ReservaDuplicadaError,
    EstadoReservaInvalidoError,
    DuracionInvalidaError,
    ServicioNoDisponibleError,
    CalculoError,
    SistemaError
)
from Logger import logger


# ── Estados de Reserva ──────────────────────────────────────────────────────

class EstadoReserva:
    PENDIENTE = "PENDIENTE"
    CONFIRMADA = "CONFIRMADA"
    EN_PROCESO = "EN_PROCESO"
    COMPLETADA = "COMPLETADA"
    CANCELADA = "CANCELADA"

    # Transiciones válidas
    TRANSICIONES = {
        PENDIENTE:   {CONFIRMADA, CANCELADA},
        CONFIRMADA:  {EN_PROCESO, CANCELADA},
        EN_PROCESO:  {COMPLETADA, CANCELADA},
        COMPLETADA:  set(),
        CANCELADA:   set()
    }

    @classmethod
    def puede_transicionar(cls, estado_actual: str, nuevo_estado: str) -> bool:
        return nuevo_estado in cls.TRANSICIONES.get(estado_actual, set())


# ── Clase Reserva ───────────────────────────────────────────────────────────

class Reserva:
    """
    Representa una reserva que integra cliente, servicio, duración y estado.
    Implementa máquina de estados con validaciones estrictas.
    """

    DURACION_MIN = 0.5   # horas
    DURACION_MAX = 24.0  # horas

    def __init__(self, cliente, servicio, duracion_horas: float,
                 fecha_inicio: Optional[datetime] = None,
                 notas: str = "", **parametros_servicio):
        try:
            self._id: str = str(uuid.uuid4())[:8].upper()
            self._fecha_creacion: datetime = datetime.now()
            self._estado: str = EstadoReserva.PENDIENTE
            self._historial_estados: List[Dict] = []
            self._costo_calculado: Optional[float] = None
            self._desglose_costo: Optional[dict] = None
            self._notas: str = notas.strip() if notas else ""
            self._parametros: dict = parametros_servicio

            # Validar y asignar cliente
            if cliente is None:
                raise SistemaError("Reserva.__init__", "Cliente no puede ser None")
            self._cliente = cliente

            # Validar y asignar servicio
            if servicio is None:
                raise SistemaError("Reserva.__init__", "Servicio no puede ser None")
            servicio.verificar_disponibilidad()
            self._servicio = servicio

            # Validar duración
            self._validar_duracion(duracion_horas)
            self._duracion_horas: float = float(duracion_horas)

            # Fecha de inicio
            self._fecha_inicio: datetime = fecha_inicio or (datetime.now() + timedelta(hours=1))
            self._fecha_fin: datetime = self._fecha_inicio + timedelta(hours=self._duracion_horas)

            # Registrar estado inicial
            self._registrar_cambio_estado(EstadoReserva.PENDIENTE, "Reserva creada")

            # Calcular costo inicial
            self._calcular_costo_interno()

            logger.exito("Reserva",
                f"Reserva {self._id} creada: {cliente.nombre} → {servicio.nombre} "
                f"({duracion_horas}h)"
            )

        except (DuracionInvalidaError, ServicioNoDisponibleError, SistemaError):
            raise
        except Exception as e:
            raise SistemaError("Reserva.__init__", str(e)) from e

    # ── Propiedades ─────────────────────────────────────────────────────────

    @property
    def id(self) -> str:
        return self._id

    @property
    def cliente(self):
        return self._cliente

    @property
    def servicio(self):
        return self._servicio

    @property
    def duracion_horas(self) -> float:
        return self._duracion_horas

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def fecha_inicio(self) -> datetime:
        return self._fecha_inicio

    @property
    def fecha_fin(self) -> datetime:
        return self._fecha_fin

    @property
    def costo_total(self) -> Optional[float]:
        return self._costo_calculado

    @property
    def desglose(self) -> Optional[dict]:
        return self._desglose_costo

    @property
    def notas(self) -> str:
        return self._notas

    @property
    def fecha_creacion(self) -> datetime:
        return self._fecha_creacion

    # ── Validaciones ────────────────────────────────────────────────────────

    def _validar_duracion(self, duracion: float):
        """Valida que la duración esté en el rango permitido."""
        try:
            dur = float(duracion)
            if not (self.DURACION_MIN <= dur <= self.DURACION_MAX):
                raise DuracionInvalidaError(dur, self.DURACION_MIN, self.DURACION_MAX)
        except DuracionInvalidaError:
            raise
        except (ValueError, TypeError):
            raise DuracionInvalidaError(duracion, self.DURACION_MIN, self.DURACION_MAX)

    # ── Cálculo de Costos ───────────────────────────────────────────────────

    def _calcular_costo_interno(self):
        """Calcula el costo con descuento del cliente e IVA."""
        try:
            descuento_cliente = self._cliente.obtener_descuento_cliente()
            desglose = self._servicio.calcular_costo_con_descuento(
                self._duracion_horas,
                descuento=descuento_cliente,
                **self._parametros
            )
            self._costo_calculado = desglose["total"]
            self._desglose_costo = desglose
        except CalculoError:
            raise
        except Exception as e:
            raise CalculoError(f"Error al calcular costo de reserva {self._id}: {e}") from e

    def recalcular_costo(self, descuento_extra: float = 0.0,
                          tasa_iva: float = None) -> dict:
        """
        Sobrecarga: recalcula el costo con parámetros adicionales.
        Permite aplicar descuentos especiales y tasas de IVA personalizadas.
        """
        try:
            from Excepciones import DescuentoInvalidoError
            if not (0 <= descuento_extra <= 100):
                raise DescuentoInvalidoError(descuento_extra)

            descuento_total = min(
                self._cliente.obtener_descuento_cliente() + descuento_extra,
                50.0  # máximo 50% descuento
            )

            kwargs = dict(self._parametros)
            if tasa_iva is not None:
                kwargs["tasa_iva"] = tasa_iva

            desglose = self._servicio.calcular_costo_con_descuento(
                self._duracion_horas,
                descuento=descuento_total,
                **kwargs
            )
            self._costo_calculado = desglose["total"]
            self._desglose_costo = desglose
            logger.info("Reserva", f"Costo recalculado para {self._id}: ${self._costo_calculado:,.0f}")
            return desglose

        except Exception as e:
            raise CalculoError(f"recalcular_costo: {e}") from e

    # ── Máquina de Estados ──────────────────────────────────────────────────

    def _registrar_cambio_estado(self, nuevo_estado: str, motivo: str = ""):
        """Registra el cambio de estado en el historial."""
        self._historial_estados.append({
            "estado": nuevo_estado,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "motivo": motivo
        })

    def _cambiar_estado(self, nuevo_estado: str, motivo: str = ""):
        """Cambia el estado con validación de transición."""
        if not EstadoReserva.puede_transicionar(self._estado, nuevo_estado):
            raise EstadoReservaInvalidoError(self._estado, f"cambiar a {nuevo_estado}")
        estado_anterior = self._estado
        self._estado = nuevo_estado
        self._registrar_cambio_estado(nuevo_estado, motivo)
        logger.info("Reserva",
            f"Reserva {self._id}: {estado_anterior} → {nuevo_estado} | {motivo}"
        )

    def confirmar(self, notas_confirmacion: str = "") -> bool:
        """
        Confirma la reserva (PENDIENTE → CONFIRMADA).
        Asigna la reserva al cliente y registra uso del servicio.
        """
        try:
            self._cambiar_estado(EstadoReserva.CONFIRMADA, notas_confirmacion or "Confirmada por usuario")
            self._cliente.agregar_reserva(self._id)
            self._servicio.registrar_uso()
            logger.exito("Reserva",
                f"Reserva {self._id} confirmada: {self._cliente.nombre} — {self._servicio.nombre}"
            )
            return True
        except EstadoReservaInvalidoError:
            raise
        except Exception as e:
            logger.error("Reserva", f"Error al confirmar reserva {self._id}", e)
            raise SistemaError("Reserva.confirmar", str(e)) from e

    def iniciar_servicio(self) -> bool:
        """Inicia el servicio (CONFIRMADA → EN_PROCESO)."""
        try:
            self._cambiar_estado(EstadoReserva.EN_PROCESO, "Servicio iniciado")
            return True
        except EstadoReservaInvalidoError:
            raise

    def completar(self) -> bool:
        """Completa la reserva (EN_PROCESO → COMPLETADA)."""
        try:
            self._cambiar_estado(EstadoReserva.COMPLETADA, "Servicio completado satisfactoriamente")
            logger.exito("Reserva", f"Reserva {self._id} completada. Total: ${self._costo_calculado:,.0f}")
            return True
        except EstadoReservaInvalidoError:
            raise

    def cancelar(self, motivo: str = "") -> bool:
        """
        Cancela la reserva desde cualquier estado activo.
        Maneja la liberación de recursos y notificación al cliente.
        """
        try:
            self._cambiar_estado(
                EstadoReserva.CANCELADA,
                motivo or "Cancelada por el sistema"
            )
            self._cliente.remover_reserva(self._id)

            # Liberar stock si es alquiler de equipo
            from Servicio import AlquilerEquipo
            if isinstance(self._servicio, AlquilerEquipo):
                cantidad = self._parametros.get("cantidad", 1)
                self._servicio.liberar_stock(cantidad)

            logger.warning("Reserva",
                f"Reserva {self._id} cancelada: {motivo or 'Sin motivo'}"
            )
            return True
        except EstadoReservaInvalidoError:
            raise
        except Exception as e:
            raise SistemaError("Reserva.cancelar", str(e)) from e

    # ── Descripción ─────────────────────────────────────────────────────────

    def describir(self) -> str:
        """Descripción completa de la reserva."""
        estado_emoji = {
            "PENDIENTE": "⏳",
            "CONFIRMADA": "✅",
            "EN_PROCESO": "▶️",
            "COMPLETADA": "✔️",
            "CANCELADA": "❌"
        }.get(self._estado, "❓")

        costo_str = f"${self._costo_calculado:,.0f}" if self._costo_calculado else "N/D"
        return (
            f"Reserva [{self._id}] {estado_emoji} {self._estado}\n"
            f"  Cliente:  {self._cliente.nombre} ({self._cliente.tipo})\n"
            f"  Servicio: {self._servicio.nombre} ({self._servicio.tipo_servicio()})\n"
            f"  Duración: {self._duracion_horas}h | Inicio: {self._fecha_inicio.strftime('%Y-%m-%d %H:%M')}\n"
            f"  Total:    {costo_str}"
        )

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "estado": self._estado,
            "cliente_id": self._cliente.id,
            "cliente_nombre": self._cliente.nombre,
            "servicio_id": self._servicio.id,
            "servicio_nombre": self._servicio.nombre,
            "tipo_servicio": self._servicio.tipo_servicio(),
            "duracion_horas": self._duracion_horas,
            "fecha_inicio": self._fecha_inicio.strftime("%Y-%m-%d %H:%M"),
            "fecha_fin": self._fecha_fin.strftime("%Y-%m-%d %H:%M"),
            "costo_total": self._costo_calculado,
            "fecha_creacion": self._fecha_creacion.strftime("%Y-%m-%d %H:%M"),
            "notas": self._notas
        }

    def __str__(self):
        return f"Reserva[{self._id}] {self._estado} — {self._cliente.nombre} / {self._servicio.nombre}"


# ── Gestor de Reservas ──────────────────────────────────────────────────────

class GestorReservas:
    """Gestiona la colección de reservas del sistema."""

    def __init__(self):
        self._reservas: List[Reserva] = []
        logger.info("GestorReservas", "Gestor de reservas inicializado")

    def crear(self, cliente, servicio, duracion_horas: float,
              fecha_inicio: Optional[datetime] = None,
              notas: str = "", **parametros) -> Reserva:
        """
        Crea una nueva reserva con validaciones completas.
        Maneja try/except/else/finally para control de flujo robusto.
        """
        try:
            # Verificar disponibilidad del servicio antes que cualquier otra validación
            servicio.verificar_disponibilidad()

            # Verificar duplicados activos
            fecha = fecha_inicio or datetime.now()
            for r in self._reservas:
                if (r.cliente.id == cliente.id
                        and r.servicio.id == servicio.id
                        and r.estado not in {EstadoReserva.CANCELADA, EstadoReserva.COMPLETADA}
                        and abs((r.fecha_inicio - fecha).total_seconds()) < 3600):
                    raise ReservaDuplicadaError(
                        cliente.nombre, servicio.nombre,
                        fecha.strftime("%Y-%m-%d %H:%M")
                    )

            reserva = Reserva(cliente, servicio, duracion_horas,
                              fecha_inicio, notas, **parametros)

        except (ReservaDuplicadaError, DuracionInvalidaError, ServicioNoDisponibleError):
            raise
        except Exception as e:
            logger.error("GestorReservas", "Error inesperado al crear reserva", e)
            raise SistemaError("GestorReservas.crear", str(e)) from e
        else:
            # Solo se ejecuta si no hubo excepción
            self._reservas.append(reserva)
            logger.operacion("CREAR_RESERVA", {
                "id": reserva.id,
                "cliente": cliente.nombre,
                "servicio": servicio.nombre,
                "horas": duracion_horas
            })
            return reserva
        finally:
            # Siempre se ejecuta
            logger.info("GestorReservas", f"Proceso de creación de reserva finalizado")

    def buscar_por_id(self, id_reserva: str) -> Reserva:
        """Busca una reserva por ID."""
        for r in self._reservas:
            if r.id == id_reserva.upper():
                return r
        raise ReservaNoEncontradaError(id_reserva)

    def listar(self, estado: Optional[str] = None,
               cliente_id: Optional[str] = None) -> List[Reserva]:
        """Lista reservas con filtros opcionales."""
        resultado = list(self._reservas)
        if estado:
            resultado = [r for r in resultado if r.estado == estado.upper()]
        if cliente_id:
            resultado = [r for r in resultado if r.cliente.id == cliente_id.upper()]
        return resultado

    def estadisticas(self) -> dict:
        """Genera estadísticas del sistema de reservas."""
        total = len(self._reservas)
        por_estado = {}
        for est in [EstadoReserva.PENDIENTE, EstadoReserva.CONFIRMADA,
                    EstadoReserva.EN_PROCESO, EstadoReserva.COMPLETADA,
                    EstadoReserva.CANCELADA]:
            por_estado[est] = sum(1 for r in self._reservas if r.estado == est)

        ingresos = sum(
            r.costo_total for r in self._reservas
            if r.estado in {EstadoReserva.CONFIRMADA, EstadoReserva.EN_PROCESO,
                            EstadoReserva.COMPLETADA}
            and r.costo_total
        )
        return {
            "total": total,
            "por_estado": por_estado,
            "ingresos_proyectados": round(ingresos, 2)
        }

    def total(self) -> int:
        return len(self._reservas)
