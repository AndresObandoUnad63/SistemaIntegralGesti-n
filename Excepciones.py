"""
Excepciones.py - Módulo de excepciones personalizadas para Software FJ
Autor: Sistema de Gestión Software FJ
Descripción: Define todas las excepciones personalizadas del sistema
"""


class SoftwareFJError(Exception):
    """Clase base para todas las excepciones del sistema Software FJ."""

    def __init__(self, mensaje: str, codigo: str = "ERR_GENERAL"):
        self.mensaje = mensaje
        self.codigo = codigo
        super().__init__(self.mensaje)

    def __str__(self):
        return f"[{self.codigo}] {self.mensaje}"


# ── Excepciones de Cliente ──────────────────────────────────────────────────

class ClienteError(SoftwareFJError):
    """Excepción base para errores relacionados con clientes."""

    def __init__(self, mensaje: str, codigo: str = "ERR_CLIENTE"):
        super().__init__(mensaje, codigo)


class ClienteNoEncontradoError(ClienteError):
    """Se lanza cuando no se encuentra un cliente en el sistema."""

    def __init__(self, identificador):
        super().__init__(
            f"Cliente con identificador '{identificador}' no encontrado en el sistema.",
            "ERR_CLIENTE_NOT_FOUND"
        )
        self.identificador = identificador


class ClienteDuplicadoError(ClienteError):
    """Se lanza cuando se intenta registrar un cliente que ya existe."""

    def __init__(self, email: str):
        super().__init__(
            f"Ya existe un cliente registrado con el email '{email}'.",
            "ERR_CLIENTE_DUPLICADO"
        )
        self.email = email


class DatosClienteInvalidosError(ClienteError):
    """Se lanza cuando los datos de un cliente son inválidos."""

    def __init__(self, campo: str, valor, razon: str = ""):
        msg = f"Dato inválido en campo '{campo}': valor='{valor}'"
        if razon:
            msg += f" — {razon}"
        super().__init__(msg, "ERR_DATOS_CLIENTE")
        self.campo = campo
        self.valor = valor


# ── Excepciones de Servicio ─────────────────────────────────────────────────

class ServicioError(SoftwareFJError):
    """Excepción base para errores relacionados con servicios."""

    def __init__(self, mensaje: str, codigo: str = "ERR_SERVICIO"):
        super().__init__(mensaje, codigo)


class ServicioNoDisponibleError(ServicioError):
    """Se lanza cuando un servicio no está disponible."""

    def __init__(self, nombre_servicio: str, razon: str = ""):
        msg = f"El servicio '{nombre_servicio}' no está disponible."
        if razon:
            msg += f" Razón: {razon}"
        super().__init__(msg, "ERR_SERVICIO_NO_DISPONIBLE")
        self.nombre_servicio = nombre_servicio


class ServicioNoEncontradoError(ServicioError):
    """Se lanza cuando no se encuentra un servicio."""

    def __init__(self, identificador):
        super().__init__(
            f"Servicio con identificador '{identificador}' no encontrado.",
            "ERR_SERVICIO_NOT_FOUND"
        )


class ParametroServicioInvalidoError(ServicioError):
    """Se lanza cuando un parámetro del servicio es inválido."""

    def __init__(self, parametro: str, valor, razon: str = ""):
        msg = f"Parámetro inválido '{parametro}': valor='{valor}'"
        if razon:
            msg += f" — {razon}"
        super().__init__(msg, "ERR_PARAM_SERVICIO")
        self.parametro = parametro


class CapacidadExcedidaError(ServicioError):
    """Se lanza cuando se supera la capacidad de un servicio."""

    def __init__(self, servicio: str, capacidad_max: int, solicitado: int):
        super().__init__(
            f"Capacidad excedida para '{servicio}': máximo={capacidad_max}, solicitado={solicitado}.",
            "ERR_CAPACIDAD_EXCEDIDA"
        )
        self.capacidad_max = capacidad_max
        self.solicitado = solicitado


# ── Excepciones de Reserva ──────────────────────────────────────────────────

class ReservaError(SoftwareFJError):
    """Excepción base para errores relacionados con reservas."""

    def __init__(self, mensaje: str, codigo: str = "ERR_RESERVA"):
        super().__init__(mensaje, codigo)


class ReservaNoEncontradaError(ReservaError):
    """Se lanza cuando no se encuentra una reserva."""

    def __init__(self, id_reserva: str):
        super().__init__(
            f"Reserva '{id_reserva}' no encontrada en el sistema.",
            "ERR_RESERVA_NOT_FOUND"
        )
        self.id_reserva = id_reserva


class ReservaDuplicadaError(ReservaError):
    """Se lanza cuando se intenta crear una reserva duplicada."""

    def __init__(self, cliente: str, servicio: str, fecha: str):
        super().__init__(
            f"Ya existe una reserva activa del cliente '{cliente}' para el servicio '{servicio}' en la fecha '{fecha}'.",
            "ERR_RESERVA_DUPLICADA"
        )


class EstadoReservaInvalidoError(ReservaError):
    """Se lanza cuando se intenta una transición de estado inválida."""

    def __init__(self, estado_actual: str, accion: str):
        super().__init__(
            f"No se puede realizar '{accion}' sobre una reserva en estado '{estado_actual}'.",
            "ERR_ESTADO_RESERVA"
        )
        self.estado_actual = estado_actual
        self.accion = accion


class DuracionInvalidaError(ReservaError):
    """Se lanza cuando la duración de una reserva es inválida."""

    def __init__(self, duracion, minimo: float = 0.5, maximo: float = 24):
        super().__init__(
            f"Duración inválida: {duracion} horas. Debe estar entre {minimo} y {maximo} horas.",
            "ERR_DURACION"
        )
        self.duracion = duracion


# ── Excepciones de Cálculo ──────────────────────────────────────────────────

class CalculoError(SoftwareFJError):
    """Se lanza cuando ocurre un error en cálculos de costos."""

    def __init__(self, detalle: str):
        super().__init__(
            f"Error de cálculo: {detalle}",
            "ERR_CALCULO"
        )


class DescuentoInvalidoError(CalculoError):
    """Se lanza cuando el descuento aplicado es inválido."""

    def __init__(self, descuento):
        super().__init__(
            f"Descuento inválido: {descuento}%. Debe estar entre 0% y 100%."
        )
        self.codigo = "ERR_DESCUENTO"


class ImpuestoInvalidoError(CalculoError):
    """Se lanza cuando la tasa de impuesto es inválida."""

    def __init__(self, impuesto):
        super().__init__(
            f"Tasa de impuesto inválida: {impuesto}%. Debe ser un valor positivo."
        )
        self.codigo = "ERR_IMPUESTO"


# ── Excepción de Sistema ────────────────────────────────────────────────────

class SistemaError(SoftwareFJError):
    """Se lanza ante fallos críticos del sistema."""

    def __init__(self, componente: str, detalle: str):
        super().__init__(
            f"Error crítico en componente '{componente}': {detalle}",
            "ERR_SISTEMA"
        )
        self.componente = componente
