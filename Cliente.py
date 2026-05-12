"""
Cliente.py - Módulo de gestión de clientes para Software FJ
Descripción: Implementa la clase abstracta EntidadSistema y la clase Cliente
             con encapsulación rigurosa y validaciones robustas.
"""

import re
import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, List

from Excepciones import (
    DatosClienteInvalidosError,
    ClienteDuplicadoError,
    ClienteNoEncontradoError,
    SistemaError
)
from Logger import logger


# ── Clase Abstracta Base ────────────────────────────────────────────────────

class EntidadSistema(ABC):
    """
    Clase abstracta que representa cualquier entidad del sistema Software FJ.
    Define la interfaz común para todos los objetos gestionados.
    """

    def __init__(self):
        self._id: str = str(uuid.uuid4())[:8].upper()
        self._fecha_creacion: datetime = datetime.now()
        self._activo: bool = True

    @property
    def id(self) -> str:
        return self._id

    @property
    def fecha_creacion(self) -> datetime:
        return self._fecha_creacion

    @property
    def activo(self) -> bool:
        return self._activo

    @abstractmethod
    def describir(self) -> str:
        """Retorna una descripción textual de la entidad."""
        pass

    @abstractmethod
    def validar(self) -> bool:
        """Valida la integridad de los datos de la entidad."""
        pass

    def desactivar(self):
        """Desactiva la entidad en el sistema."""
        self._activo = False

    def activar(self):
        """Activa la entidad en el sistema."""
        self._activo = True

    def __repr__(self):
        return f"{self.__class__.__name__}(id={self._id})"


# ── Clase Cliente ───────────────────────────────────────────────────────────

class Cliente(EntidadSistema):
    """
    Representa un cliente de Software FJ con datos encapsulados y validados.
    Hereda de EntidadSistema e implementa encapsulación estricta.
    """

    # Expresiones regulares para validación
    _PATRON_EMAIL = re.compile(r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$')
    _PATRON_TELEFONO = re.compile(r'^\+?[0-9\s\-]{7,15}$')
    _PATRON_NOMBRE = re.compile(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\s\'\-]{2,60}$')

    def __init__(self, nombre: str, email: str, telefono: str,
                 empresa: str = "", tipo: str = "natural"):
        try:
            super().__init__()
            self._nombre: str = ""
            self._email: str = ""
            self._telefono: str = ""
            self._empresa: str = ""
            self._tipo: str = ""
            self._reservas_ids: List[str] = []
            self._historial: List[str] = []

            # Setters con validación
            self.nombre = nombre
            self.email = email
            self.telefono = telefono
            self.empresa = empresa
            self.tipo = tipo

            logger.exito("Cliente", f"Cliente creado: {self._nombre} ({self._id})")

        except DatosClienteInvalidosError:
            raise
        except Exception as e:
            raise SistemaError("Cliente.__init__", str(e)) from e

    # ── Propiedades con validación ──────────────────────────────────────────

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str):
        try:
            if not valor or not isinstance(valor, str):
                raise DatosClienteInvalidosError("nombre", valor, "No puede estar vacío")
            valor = valor.strip()
            if not self._PATRON_NOMBRE.match(valor):
                raise DatosClienteInvalidosError(
                    "nombre", valor,
                    "Solo letras, espacios y caracteres especiales (2-60 caracteres)"
                )
            self._nombre = valor
        except DatosClienteInvalidosError:
            raise
        except Exception as e:
            raise DatosClienteInvalidosError("nombre", valor, str(e)) from e

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, valor: str):
        try:
            if not valor or not isinstance(valor, str):
                raise DatosClienteInvalidosError("email", valor, "No puede estar vacío")
            valor = valor.strip().lower()
            if not self._PATRON_EMAIL.match(valor):
                raise DatosClienteInvalidosError("email", valor, "Formato de email inválido")
            self._email = valor
        except DatosClienteInvalidosError:
            raise
        except Exception as e:
            raise DatosClienteInvalidosError("email", valor, str(e)) from e

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str):
        try:
            if not valor or not isinstance(valor, str):
                raise DatosClienteInvalidosError("telefono", valor, "No puede estar vacío")
            valor = valor.strip()
            if not self._PATRON_TELEFONO.match(valor):
                raise DatosClienteInvalidosError(
                    "telefono", valor,
                    "Formato inválido: debe tener entre 7 y 15 dígitos"
                )
            self._telefono = valor
        except DatosClienteInvalidosError:
            raise
        except Exception as e:
            raise DatosClienteInvalidosError("telefono", valor, str(e)) from e

    @property
    def empresa(self) -> str:
        return self._empresa

    @empresa.setter
    def empresa(self, valor: str):
        self._empresa = valor.strip() if valor else ""

    @property
    def tipo(self) -> str:
        return self._tipo

    @tipo.setter
    def tipo(self, valor: str):
        tipos_validos = {"natural", "juridico", "vip"}
        valor = valor.strip().lower() if valor else "natural"
        if valor not in tipos_validos:
            raise DatosClienteInvalidosError(
                "tipo", valor,
                f"Tipo inválido. Opciones: {', '.join(tipos_validos)}"
            )
        self._tipo = valor

    @property
    def reservas_ids(self) -> List[str]:
        return list(self._reservas_ids)

    # ── Métodos de Negocio ──────────────────────────────────────────────────

    def agregar_reserva(self, id_reserva: str):
        """Agrega el ID de una reserva al historial del cliente."""
        if id_reserva not in self._reservas_ids:
            self._reservas_ids.append(id_reserva)
            self._historial.append(
                f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] Reserva {id_reserva} asignada"
            )

    def remover_reserva(self, id_reserva: str):
        """Remueve el ID de una reserva del cliente."""
        if id_reserva in self._reservas_ids:
            self._reservas_ids.remove(id_reserva)
            self._historial.append(
                f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] Reserva {id_reserva} removida"
            )

    def obtener_descuento_cliente(self) -> float:
        """
        Retorna el porcentaje de descuento según el tipo de cliente.
        Polimorfismo implícito según el tipo.
        """
        descuentos = {
            "natural": 0.0,
            "juridico": 10.0,
            "vip": 20.0
        }
        return descuentos.get(self._tipo, 0.0)

    def historial(self) -> List[str]:
        """Retorna el historial de acciones del cliente."""
        return list(self._historial)

    # ── Métodos Abstractos Implementados ───────────────────────────────────

    def describir(self) -> str:
        empresa_str = f" | Empresa: {self._empresa}" if self._empresa else ""
        return (
            f"Cliente [{self._id}] — {self._nombre} | "
            f"Email: {self._email} | Tel: {self._telefono} | "
            f"Tipo: {self._tipo.upper()}{empresa_str} | "
            f"Reservas: {len(self._reservas_ids)}"
        )

    def validar(self) -> bool:
        """Valida que todos los campos obligatorios estén completos y sean válidos."""
        try:
            assert self._nombre, "Nombre vacío"
            assert self._email, "Email vacío"
            assert self._telefono, "Teléfono vacío"
            assert self._tipo in {"natural", "juridico", "vip"}, "Tipo inválido"
            return True
        except AssertionError:
            return False

    def to_dict(self) -> dict:
        """Serializa el cliente a diccionario."""
        return {
            "id": self._id,
            "nombre": self._nombre,
            "email": self._email,
            "telefono": self._telefono,
            "empresa": self._empresa,
            "tipo": self._tipo,
            "activo": self._activo,
            "fecha_creacion": self._fecha_creacion.strftime("%Y-%m-%d %H:%M"),
            "num_reservas": len(self._reservas_ids)
        }

    def __str__(self):
        return f"{self._nombre} ({self._email})"


# ── Gestor de Clientes ──────────────────────────────────────────────────────

class GestorClientes:
    """
    Gestiona la colección de clientes del sistema.
    Implementa operaciones CRUD sin base de datos.
    """

    def __init__(self):
        self._clientes: List[Cliente] = []
        logger.info("GestorClientes", "Gestor de clientes inicializado")

    def registrar(self, nombre: str, email: str, telefono: str,
                  empresa: str = "", tipo: str = "natural") -> Cliente:
        """
        Registra un nuevo cliente en el sistema.
        Raises: ClienteDuplicadoError si el email ya existe.
        """
        try:
            # Verificar duplicado
            email_norm = email.strip().lower()
            for c in self._clientes:
                if c.email == email_norm:
                    raise ClienteDuplicadoError(email_norm)

            cliente = Cliente(nombre, email, telefono, empresa, tipo)
            self._clientes.append(cliente)
            logger.operacion("REGISTRAR_CLIENTE", {
                "id": cliente.id, "nombre": nombre, "tipo": tipo
            })
            return cliente

        except (ClienteDuplicadoError, DatosClienteInvalidosError):
            raise
        except Exception as e:
            raise SistemaError("GestorClientes.registrar", str(e)) from e

    def buscar_por_id(self, id_cliente: str) -> Cliente:
        """Busca un cliente por su ID."""
        for c in self._clientes:
            if c.id == id_cliente.upper():
                return c
        raise ClienteNoEncontradoError(id_cliente)

    def buscar_por_email(self, email: str) -> Cliente:
        """Busca un cliente por su email."""
        email_norm = email.strip().lower()
        for c in self._clientes:
            if c.email == email_norm:
                return c
        raise ClienteNoEncontradoError(email)

    def listar(self, solo_activos: bool = True) -> List[Cliente]:
        """Lista todos los clientes, opcionalmente solo los activos."""
        if solo_activos:
            return [c for c in self._clientes if c.activo]
        return list(self._clientes)

    def eliminar(self, id_cliente: str) -> bool:
        """Desactiva un cliente (eliminación lógica)."""
        try:
            cliente = self.buscar_por_id(id_cliente)
            cliente.desactivar()
            logger.warning("GestorClientes", f"Cliente desactivado: {cliente.nombre} ({id_cliente})")
            return True
        except ClienteNoEncontradoError:
            raise

    def total(self) -> int:
        return len(self._clientes)

    def __len__(self):
        return self.total()
