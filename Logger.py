"""
Logger.py - Módulo de registro de eventos y errores para Software FJ
Descripción: Gestiona el registro persistente de eventos en Logs.txt
"""

import os
import traceback
from datetime import datetime
from typing import Optional


class Logger:
    """
    Clase Singleton para gestión centralizada de logs del sistema.
    Registra eventos, advertencias y errores en archivo Logs.txt.
    """

    _instancia = None

    # Niveles de log
    INFO    = "INFO"
    WARNING = "WARNING"
    ERROR   = "ERROR"
    CRITICO = "CRITICO"
    EXITO   = "EXITO"

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._inicializado = False
        return cls._instancia

    def _inicializar(self):
        """Inicializa el logger y crea el archivo si no existe."""
        if self._inicializado:
            return
        self._inicializado = True
        # Ruta del archivo de logs junto al script
        self._log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Logs.txt")
        self._buffer = []
        try:
            with open(self._log_path, "a", encoding="utf-8") as f:
                separador = "=" * 70
                f.write(f"\n{separador}\n")
                f.write(f"  SESIÓN INICIADA: {self._timestamp()}\n")
                f.write(f"  Sistema: Software FJ — Gestión de Servicios\n")
                f.write(f"{separador}\n\n")
        except OSError as e:
            print(f"[Logger] No se pudo inicializar el archivo de logs: {e}")

    def _timestamp(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _escribir(self, nivel: str, componente: str, mensaje: str, detalle: str = ""):
        """Escribe una entrada en el archivo de logs."""
        # Inicialización lazy para evitar problemas de importación circular
        if not hasattr(self, '_inicializado') or not self._inicializado:
            self._inicializar()

        entrada = f"[{self._timestamp()}] [{nivel:8s}] [{componente}] {mensaje}"
        if detalle:
            entrada += f"\n           DETALLE: {detalle}"
        entrada += "\n"

        self._buffer.append(entrada)

        try:
            with open(self._log_path, "a", encoding="utf-8") as f:
                f.write(entrada)
        except OSError:
            pass  # Si no puede escribir en archivo, mantiene en buffer

    def info(self, componente: str, mensaje: str):
        """Registra un evento informativo."""
        self._escribir(self.INFO, componente, mensaje)

    def exito(self, componente: str, mensaje: str):
        """Registra una operación exitosa."""
        self._escribir(self.EXITO, componente, f"✓ {mensaje}")

    def warning(self, componente: str, mensaje: str, detalle: str = ""):
        """Registra una advertencia."""
        self._escribir(self.WARNING, componente, f"⚠ {mensaje}", detalle)

    def error(self, componente: str, mensaje: str, excepcion: Optional[Exception] = None):
        """Registra un error con traza opcional."""
        detalle = ""
        if excepcion:
            detalle = f"{type(excepcion).__name__}: {excepcion}"
            tb = traceback.format_exc()
            if tb and tb.strip() != "NoneType: None":
                detalle += f"\n           TRAZA:\n{tb}"
        self._escribir(self.ERROR, componente, f"✗ {mensaje}", detalle)

    def critico(self, componente: str, mensaje: str, excepcion: Optional[Exception] = None):
        """Registra un error crítico."""
        detalle = ""
        if excepcion:
            detalle = f"{type(excepcion).__name__}: {excepcion}"
        self._escribir(self.CRITICO, componente, f"🔴 {mensaje}", detalle)

    def operacion(self, operacion: str, datos: dict):
        """Registra una operación del sistema con sus datos."""
        resumen = ", ".join(f"{k}={v}" for k, v in datos.items())
        self._escribir(self.INFO, "OPERACION", f"{operacion} | {resumen}")

    def obtener_logs_recientes(self, n: int = 50) -> list:
        """Retorna los últimos n registros del buffer en memoria."""
        if not hasattr(self, '_buffer'):
            self._inicializar()
        return self._buffer[-n:]

    def leer_logs_archivo(self, n_lineas: int = 100) -> str:
        """Lee las últimas n_lineas del archivo de logs."""
        if not hasattr(self, '_log_path'):
            self._inicializar()
        try:
            with open(self._log_path, "r", encoding="utf-8") as f:
                lineas = f.readlines()
            return "".join(lineas[-n_lineas:])
        except OSError as e:
            return f"No se pudo leer el archivo de logs: {e}"

    def cerrar_sesion(self):
        """Registra el cierre de sesión."""
        if not hasattr(self, '_log_path'):
            return
        try:
            with open(self._log_path, "a", encoding="utf-8") as f:
                f.write(f"\n{'=' * 70}\n")
                f.write(f"  SESIÓN CERRADA: {self._timestamp()}\n")
                f.write(f"{'=' * 70}\n\n")
        except OSError:
            pass


# Instancia global del logger (se inicializa al primer uso)
logger = Logger()
logger._inicializar()
