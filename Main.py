"""
Main.py - Interfaz Principal Software FJ
Descripción: GUI moderna con Tkinter para gestión de clientes,
             servicios y reservas. Simula 10+ operaciones completas.
"""

import tkinter as tk
from tkinter import ttk, messagebox, font
from datetime import datetime, timedelta
import sys
import os

# Añadir directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from Logger import logger
from Cliente import Cliente, GestorClientes
from Servicio import (
    Servicio, GestorServicios,
    ReservaSala, AlquilerEquipo, AsesoriaEspecializada
)
from Reserva import Reserva, GestorReservas, EstadoReserva
from Excepciones import (
    SoftwareFJError,
    ClienteDuplicadoError, ClienteNoEncontradoError, DatosClienteInvalidosError,
    ServicioNoDisponibleError, ServicioNoEncontradoError, ParametroServicioInvalidoError,
    CapacidadExcedidaError, ReservaDuplicadaError, ReservaNoEncontradaError,
    EstadoReservaInvalidoError, DuracionInvalidaError,
    DescuentoInvalidoError, CalculoError
)


# ── Paleta de Colores ───────────────────────────────────────────────────────
C = {
    "bg_dark":    "#0F1117",
    "bg_card":    "#1A1D27",
    "bg_input":   "#22263A",
    "bg_hover":   "#2A2F45",
    "accent":     "#4F8EF7",
    "accent2":    "#7C4DFF",
    "success":    "#00C896",
    "warning":    "#FFB74D",
    "error":      "#FF5370",
    "text":       "#E8EAF6",
    "text_dim":   "#8892B0",
    "border":     "#2E3250",
    "gold":       "#FFD700",
}

FONT_TITLE = ("Segoe UI", 22, "bold")
FONT_HEAD  = ("Segoe UI", 13, "bold")
FONT_BODY  = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 9)
FONT_MONO  = ("Consolas", 9)
FONT_BTN   = ("Segoe UI", 10, "bold")


# ── Widget Helpers ──────────────────────────────────────────────────────────

def make_btn(parent, text, command, color=None, width=16, pady=6):
    bg = color or C["accent"]
    fg = C["bg_dark"] if bg in (C["success"], C["gold"]) else C["text"]
    btn = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg, activebackground=C["bg_hover"],
        activeforeground=C["text"], relief="flat",
        font=FONT_BTN, cursor="hand2",
        padx=12, pady=pady, width=width, bd=0
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=C["bg_hover"]))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    return btn


def make_label(parent, text, font_=None, color=None, anchor="w"):
    return tk.Label(
        parent, text=text,
        font=font_ or FONT_BODY,
        fg=color or C["text"],
        bg=C["bg_card"], anchor=anchor
    )


def make_entry(parent, width=30, show=None):
    e = tk.Entry(
        parent, width=width, bg=C["bg_input"],
        fg=C["text"], insertbackground=C["text"],
        relief="flat", font=FONT_BODY,
        highlightbackground=C["border"],
        highlightthickness=1,
        show=show or ""
    )
    return e


def make_combo(parent, values, width=27):
    style = ttk.Style()
    style.configure("Dark.TCombobox",
        fieldbackground=C["bg_input"],
        background=C["bg_input"],
        foreground=C["text"],
        selectbackground=C["accent"],
        arrowcolor=C["text"]
    )
    c = ttk.Combobox(
        parent, values=values, width=width,
        state="readonly", style="Dark.TCombobox", font=FONT_BODY
    )
    return c


def card_frame(parent, **kwargs):
    return tk.Frame(parent, bg=C["bg_card"],
                    highlightbackground=C["border"],
                    highlightthickness=1, **kwargs)


def separator(parent, pady=4):
    f = tk.Frame(parent, bg=C["border"], height=1)
    f.pack(fill="x", pady=pady)
    return f


# ── Clase Principal de la Aplicación ───────────────────────────────────────

class SoftwareFJApp:
    """Aplicación principal con interfaz Tkinter moderna."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self._setup_window()
        self._init_data()
        self._build_ui()
        self._simular_operaciones_iniciales()

    def _setup_window(self):
        self.root.title("Software FJ — Sistema de Gestión de Servicios")
        self.root.configure(bg=C["bg_dark"])
        w, h = 1300, 840
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")
        self.root.minsize(1100, 700)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _init_data(self):
        self.gestor_clientes  = GestorClientes()
        self.gestor_servicios = GestorServicios()
        self.gestor_reservas  = GestorReservas()
        self._status_var = tk.StringVar(value="Sistema listo")

    # ── UI Principal ────────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook", background=C["bg_dark"], borderwidth=0)
        style.configure("TNotebook.Tab",
            background=C["bg_card"], foreground=C["text_dim"],
            padding=[18, 8], font=FONT_BTN, borderwidth=0)
        style.map("TNotebook.Tab",
            background=[("selected", C["accent"]), ("active", C["bg_hover"])],
            foreground=[("selected", C["bg_dark"]), ("active", C["text"])])

        self.tab_dashboard = tk.Frame(self.notebook, bg=C["bg_dark"])
        self.tab_clientes  = tk.Frame(self.notebook, bg=C["bg_dark"])
        self.tab_servicios = tk.Frame(self.notebook, bg=C["bg_dark"])
        self.tab_reservas  = tk.Frame(self.notebook, bg=C["bg_dark"])
        self.tab_logs      = tk.Frame(self.notebook, bg=C["bg_dark"])

        self.notebook.add(self.tab_dashboard, text="  📊 Dashboard  ")
        self.notebook.add(self.tab_clientes,  text="  👤 Clientes  ")
        self.notebook.add(self.tab_servicios, text="  🛠 Servicios  ")
        self.notebook.add(self.tab_reservas,  text="  📅 Reservas  ")
        self.notebook.add(self.tab_logs,      text="  📋 Logs  ")

        self._build_tab_dashboard()
        self._build_tab_clientes()
        self._build_tab_servicios()
        self._build_tab_reservas()
        self._build_tab_logs()

        self._build_statusbar()

    def _build_header(self):
        header = tk.Frame(self.root, bg=C["bg_card"], height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="⬡", font=("Segoe UI", 26), fg=C["accent"],
                 bg=C["bg_card"]).pack(side="left", padx=(18, 6), pady=12)
        tk.Label(header, text="Software FJ", font=("Segoe UI", 20, "bold"),
                 fg=C["text"], bg=C["bg_card"]).pack(side="left", pady=12)
        tk.Label(header, text="Sistema de Gestión de Servicios",
                 font=("Segoe UI", 10), fg=C["text_dim"],
                 bg=C["bg_card"]).pack(side="left", padx=(8, 0), pady=18)

        self._clock_var = tk.StringVar()
        tk.Label(header, textvariable=self._clock_var,
                 font=FONT_SMALL, fg=C["text_dim"],
                 bg=C["bg_card"]).pack(side="right", padx=20)
        self._tick_clock()

    def _tick_clock(self):
        self._clock_var.set(datetime.now().strftime("%Y-%m-%d  %H:%M:%S"))
        self.root.after(1000, self._tick_clock)

    def _build_statusbar(self):
        bar = tk.Frame(self.root, bg=C["bg_card"], height=26)
        bar.pack(fill="x", side="bottom")
        tk.Label(bar, textvariable=self._status_var,
                 font=FONT_SMALL, fg=C["text_dim"],
                 bg=C["bg_card"], anchor="w").pack(side="left", padx=12)

    def _set_status(self, msg: str):
        self._status_var.set(f"  {msg}")
        logger.info("UI", msg)

    # ════════════════════════════════════════════════════════════════════════
    # TAB: DASHBOARD
    # ════════════════════════════════════════════════════════════════════════

    def _build_tab_dashboard(self):
        p = self.tab_dashboard
        tk.Label(p, text="Dashboard General", font=FONT_TITLE,
                 fg=C["accent"], bg=C["bg_dark"]).pack(pady=(16, 4), padx=20, anchor="w")
        tk.Label(p, text="Resumen del sistema en tiempo real",
                 font=FONT_SMALL, fg=C["text_dim"],
                 bg=C["bg_dark"]).pack(padx=20, anchor="w")

        self._metrics_frame = tk.Frame(p, bg=C["bg_dark"])
        self._metrics_frame.pack(fill="x", padx=20, pady=14)

        self._metric_vars = {}
        metricas = [
            ("👥 Clientes",  "clientes",  C["accent"]),
            ("🛠 Servicios", "servicios", C["accent2"]),
            ("📅 Reservas",  "reservas",  C["success"]),
            ("💰 Ingresos",  "ingresos",  C["gold"]),
        ]
        for i, (label, key, color) in enumerate(metricas):
            self._build_metric_card(self._metrics_frame, label, key, color, i)

        mid = tk.Frame(p, bg=C["bg_dark"])
        mid.pack(fill="both", expand=True, padx=20, pady=4)

        left = card_frame(mid)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tk.Label(left, text="Reservas Recientes", font=FONT_HEAD,
                 fg=C["text"], bg=C["bg_card"]).pack(anchor="w", padx=12, pady=(10, 4))
        separator(left)
        self._dash_reservas_text = tk.Text(
            left, bg=C["bg_card"], fg=C["text"],
            font=FONT_MONO, relief="flat", wrap="word",
            state="disabled", height=14
        )
        self._dash_reservas_text.pack(fill="both", expand=True, padx=8, pady=8)

        right = card_frame(mid)
        right.pack(side="right", fill="both", expand=True, padx=(6, 0))
        tk.Label(right, text="Actividad Reciente", font=FONT_HEAD,
                 fg=C["text"], bg=C["bg_card"]).pack(anchor="w", padx=12, pady=(10, 4))
        separator(right)
        self._dash_log_text = tk.Text(
            right, bg=C["bg_card"], fg=C["text_dim"],
            font=FONT_MONO, relief="flat", wrap="word",
            state="disabled", height=14
        )
        self._dash_log_text.pack(fill="both", expand=True, padx=8, pady=8)

        make_btn(p, "🔄 Actualizar Dashboard", self._refresh_dashboard,
                 color=C["accent"], width=24).pack(pady=8)

    def _build_metric_card(self, parent, label, key, color, col):
        card = card_frame(parent, padx=8)
        card.grid(row=0, column=col, padx=6, pady=4, sticky="nsew")
        parent.columnconfigure(col, weight=1)
        tk.Label(card, text=label, font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(10, 0))
        var = tk.StringVar(value="0")
        self._metric_vars[key] = var
        tk.Label(card, textvariable=var, font=("Segoe UI", 28, "bold"),
                 fg=color, bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(0, 10))

    def _refresh_dashboard(self):
        try:
            n_cli = len(self.gestor_clientes.listar())
            n_srv = self.gestor_servicios.total()
            n_res = self.gestor_reservas.total()
            stats = self.gestor_reservas.estadisticas()
            ingresos = stats["ingresos_proyectados"]

            self._metric_vars["clientes"].set(str(n_cli))
            self._metric_vars["servicios"].set(str(n_srv))
            self._metric_vars["reservas"].set(str(n_res))
            self._metric_vars["ingresos"].set(f"${ingresos:,.0f}")

            self._dash_reservas_text.config(state="normal")
            self._dash_reservas_text.delete("1.0", "end")
            reservas = self.gestor_reservas.listar()
            if not reservas:
                self._dash_reservas_text.insert("end", "  No hay reservas registradas.\n")
            for r in reservas[-8:]:
                icon = {"PENDIENTE": "⏳", "CONFIRMADA": "✅", "EN_PROCESO": "▶",
                        "COMPLETADA": "✔", "CANCELADA": "✗"}.get(r.estado, "?")
                costo = r.costo_total or 0
                line = (f"  {icon} [{r.id}] {r.cliente.nombre[:16]:<16} "
                        f"→ {r.servicio.nombre[:18]:<18} "
                        f"${costo:>10,.0f}  {r.estado}\n")
                self._dash_reservas_text.insert("end", line)
            self._dash_reservas_text.config(state="disabled")

            self._dash_log_text.config(state="normal")
            self._dash_log_text.delete("1.0", "end")
            for entry in logger.obtener_logs_recientes(20):
                self._dash_log_text.insert("end", entry)
            self._dash_log_text.see("end")
            self._dash_log_text.config(state="disabled")

        except Exception as e:
            logger.error("Dashboard", "Error al actualizar dashboard", e)

    # ════════════════════════════════════════════════════════════════════════
    # TAB: CLIENTES
    # ════════════════════════════════════════════════════════════════════════

    def _build_tab_clientes(self):
        p = self.tab_clientes
        tk.Label(p, text="Gestión de Clientes", font=FONT_TITLE,
                 fg=C["accent"], bg=C["bg_dark"]).pack(pady=(16, 4), padx=20, anchor="w")

        content = tk.Frame(p, bg=C["bg_dark"])
        content.pack(fill="both", expand=True, padx=20, pady=8)

        # Formulario
        form = card_frame(content, padx=10)
        form.pack(side="left", fill="y", padx=(0, 10), ipadx=6)

        tk.Label(form, text="Registrar Cliente", font=FONT_HEAD,
                 fg=C["accent"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(12, 4))
        separator(form)

        fields = [
            ("Nombre completo *", "cli_nombre"),
            ("Email *",           "cli_email"),
            ("Teléfono *",        "cli_telefono"),
            ("Empresa",           "cli_empresa"),
        ]
        self._cli_vars = {}
        for label, key in fields:
            tk.Label(form, text=label, font=FONT_SMALL,
                     fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(6, 1))
            e = make_entry(form, width=28)
            e.pack(padx=10, pady=(0, 4))
            self._cli_vars[key] = e

        tk.Label(form, text="Tipo de cliente *", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(6, 1))
        self._cli_tipo = make_combo(form, ["natural", "juridico", "vip"], width=26)
        self._cli_tipo.set("natural")
        self._cli_tipo.pack(padx=10, pady=(0, 8))

        btn_row = tk.Frame(form, bg=C["bg_card"])
        btn_row.pack(fill="x", padx=8, pady=8)
        make_btn(btn_row, "➕ Registrar", self._registrar_cliente,
                 color=C["success"], width=13).pack(side="left", padx=4)
        make_btn(btn_row, "🗑 Limpiar", self._limpiar_form_cliente,
                 color=C["bg_hover"], width=10).pack(side="left", padx=4)

        # Panel de lista
        list_panel = card_frame(content)
        list_panel.pack(side="right", fill="both", expand=True)

        tk.Label(list_panel, text="Clientes Registrados", font=FONT_HEAD,
                 fg=C["text"], bg=C["bg_card"]).pack(anchor="w", padx=12, pady=(10, 4))
        separator(list_panel)

        search_row = tk.Frame(list_panel, bg=C["bg_card"])
        search_row.pack(fill="x", padx=10, pady=6)
        tk.Label(search_row, text="🔍", fg=C["text_dim"],
                 bg=C["bg_card"]).pack(side="left", padx=(0, 4))
        self._cli_search = make_entry(search_row, width=30)
        self._cli_search.pack(side="left")
        self._cli_search.bind("<KeyRelease>", lambda e: self._filtrar_clientes())

        cols = ("ID", "Nombre", "Email", "Teléfono", "Tipo", "Reservas", "Estado")
        self._cli_tree = self._make_tree(
            list_panel, cols, heights=[60, 120, 160, 80, 60, 60, 60]
        )

        act_row = tk.Frame(list_panel, bg=C["bg_card"])
        act_row.pack(fill="x", padx=10, pady=8)
        make_btn(act_row, "🔄 Actualizar", self._listar_clientes,
                 color=C["accent"], width=13).pack(side="left", padx=4)
        make_btn(act_row, "❌ Desactivar", self._desactivar_cliente,
                 color=C["error"], width=12).pack(side="left", padx=4)
        make_btn(act_row, "ℹ Detalle", self._detalle_cliente,
                 color=C["accent2"], width=10).pack(side="left", padx=4)

    def _registrar_cliente(self):
        try:
            nombre   = self._cli_vars["cli_nombre"].get().strip()
            email    = self._cli_vars["cli_email"].get().strip()
            telefono = self._cli_vars["cli_telefono"].get().strip()
            empresa  = self._cli_vars["cli_empresa"].get().strip()
            tipo     = self._cli_tipo.get()

            cliente = self.gestor_clientes.registrar(nombre, email, telefono, empresa, tipo)
            self._listar_clientes()
            self._limpiar_form_cliente()
            self._set_status(f"✓ Cliente '{cliente.nombre}' registrado.")
            messagebox.showinfo("Éxito", f"Cliente registrado:\n{cliente.describir()}")
            self._refresh_dashboard()

        except ClienteDuplicadoError as e:
            logger.error("UI.Clientes", str(e))
            messagebox.showerror("Duplicado", str(e))
        except DatosClienteInvalidosError as e:
            logger.error("UI.Clientes", str(e))
            messagebox.showerror("Dato Inválido", str(e))
        except SoftwareFJError as e:
            logger.error("UI.Clientes", str(e))
            messagebox.showerror("Error", str(e))
        except Exception as e:
            logger.critico("UI.Clientes", "Error inesperado", e)
            messagebox.showerror("Error Crítico", f"Error inesperado:\n{e}")

    def _limpiar_form_cliente(self):
        for e in self._cli_vars.values():
            e.delete(0, "end")
        self._cli_tipo.set("natural")

    def _listar_clientes(self, filtro: str = ""):
        for item in self._cli_tree.get_children():
            self._cli_tree.delete(item)
        try:
            for c in self.gestor_clientes.listar(solo_activos=False):
                if filtro and filtro.lower() not in c.nombre.lower() \
                        and filtro.lower() not in c.email.lower():
                    continue
                estado_str = "Activo" if c.activo else "Inactivo"
                self._cli_tree.insert("", "end", values=(
                    c.id, c.nombre, c.email, c.telefono,
                    c.tipo.upper(), len(c.reservas_ids), estado_str
                ))
        except Exception as e:
            logger.error("UI", "Error listando clientes", e)

    def _filtrar_clientes(self):
        self._listar_clientes(filtro=self._cli_search.get())

    def _desactivar_cliente(self):
        sel = self._cli_tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Seleccione un cliente primero.")
            return
        id_cli = self._cli_tree.item(sel[0])["values"][0]
        try:
            if messagebox.askyesno("Confirmar", f"¿Desactivar cliente {id_cli}?"):
                self.gestor_clientes.eliminar(str(id_cli))
                self._listar_clientes()
                self._set_status(f"Cliente {id_cli} desactivado.")
        except ClienteNoEncontradoError as e:
            messagebox.showerror("Error", str(e))

    def _detalle_cliente(self):
        sel = self._cli_tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Seleccione un cliente.")
            return
        id_cli = str(self._cli_tree.item(sel[0])["values"][0])
        try:
            cliente = self.gestor_clientes.buscar_por_id(id_cli)
            info = cliente.describir() + "\n\nHistorial:\n" + \
                   "\n".join(cliente.historial() or ["Sin historial"])
            messagebox.showinfo(f"Detalle — {cliente.nombre}", info)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ════════════════════════════════════════════════════════════════════════
    # TAB: SERVICIOS
    # ════════════════════════════════════════════════════════════════════════

    def _build_tab_servicios(self):
        p = self.tab_servicios
        tk.Label(p, text="Gestión de Servicios", font=FONT_TITLE,
                 fg=C["accent"], bg=C["bg_dark"]).pack(pady=(16, 4), padx=20, anchor="w")

        content = tk.Frame(p, bg=C["bg_dark"])
        content.pack(fill="both", expand=True, padx=20, pady=8)

        form = card_frame(content, padx=10)
        form.pack(side="left", fill="y", padx=(0, 10), ipadx=4)

        tk.Label(form, text="Agregar Servicio", font=FONT_HEAD,
                 fg=C["accent"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(12, 4))
        separator(form)

        tk.Label(form, text="Tipo de servicio *", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(6, 1))
        self._srv_tipo = make_combo(form,
            ["Reserva de Sala", "Alquiler de Equipo", "Asesoría Especializada"], width=26)
        self._srv_tipo.set("Reserva de Sala")
        self._srv_tipo.pack(padx=10, pady=(0, 6))
        self._srv_tipo.bind("<<ComboboxSelected>>", self._on_srv_tipo_change)

        tk.Label(form, text="Nombre del servicio *", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(4, 1))
        self._srv_nombre = make_entry(form, width=28)
        self._srv_nombre.pack(padx=10, pady=(0, 4))

        self._srv_opciones_frame = tk.Frame(form, bg=C["bg_card"])
        self._srv_opciones_frame.pack(fill="x", padx=0)
        self._srv_vars = {}
        self._build_opciones_sala()

        btn_row = tk.Frame(form, bg=C["bg_card"])
        btn_row.pack(fill="x", padx=8, pady=10)
        make_btn(btn_row, "➕ Crear", self._crear_servicio,
                 color=C["success"], width=12).pack(side="left", padx=4)
        make_btn(btn_row, "🗑 Limpiar", self._limpiar_form_servicio,
                 color=C["bg_hover"], width=10).pack(side="left", padx=4)

        list_panel = card_frame(content)
        list_panel.pack(side="right", fill="both", expand=True)

        tk.Label(list_panel, text="Servicios Disponibles", font=FONT_HEAD,
                 fg=C["text"], bg=C["bg_card"]).pack(anchor="w", padx=12, pady=(10, 4))
        separator(list_panel)

        cols = ("ID", "Tipo", "Nombre", "Precio Base", "Disponible", "Usos")
        self._srv_tree = self._make_tree(
            list_panel, cols, heights=[60, 140, 180, 80, 80, 50]
        )

        act_row = tk.Frame(list_panel, bg=C["bg_card"])
        act_row.pack(fill="x", padx=10, pady=8)
        make_btn(act_row, "🔄 Actualizar", self._listar_servicios,
                 color=C["accent"], width=12).pack(side="left", padx=4)
        make_btn(act_row, "⚡ Toggle Disp.", self._toggle_disponibilidad,
                 color=C["warning"], width=13).pack(side="left", padx=4)
        make_btn(act_row, "💰 Calcular", self._calcular_costo_dialog,
                 color=C["accent2"], width=12).pack(side="left", padx=4)

    def _on_srv_tipo_change(self, event=None):
        for w in self._srv_opciones_frame.winfo_children():
            w.destroy()
        self._srv_vars.clear()
        tipo = self._srv_tipo.get()
        if tipo == "Reserva de Sala":
            self._build_opciones_sala()
        elif tipo == "Alquiler de Equipo":
            self._build_opciones_equipo()
        else:
            self._build_opciones_asesoria()

    def _build_opciones_sala(self):
        f = self._srv_opciones_frame
        tk.Label(f, text="Capacidad *", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(4, 1))
        cap = make_combo(f, list(ReservaSala.CAPACIDADES_VALIDAS.keys()), width=26)
        cap.set("mediana")
        cap.pack(padx=10, pady=(0, 4))
        self._srv_vars["capacidad"] = cap

        row = tk.Frame(f, bg=C["bg_card"])
        row.pack(fill="x", padx=10, pady=4)
        proy_var = tk.BooleanVar()
        vid_var  = tk.BooleanVar()
        tk.Checkbutton(row, text="Proyector", variable=proy_var,
                       bg=C["bg_card"], fg=C["text"], activebackground=C["bg_card"],
                       selectcolor=C["bg_input"], font=FONT_SMALL).pack(side="left", padx=4)
        tk.Checkbutton(row, text="Videoconferencia", variable=vid_var,
                       bg=C["bg_card"], fg=C["text"], activebackground=C["bg_card"],
                       selectcolor=C["bg_input"], font=FONT_SMALL).pack(side="left", padx=4)
        self._srv_vars["proyector"]        = proy_var
        self._srv_vars["videoconferencia"] = vid_var

    def _build_opciones_equipo(self):
        f = self._srv_opciones_frame
        tk.Label(f, text="Tipo de equipo *", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(4, 1))
        eq = make_combo(f, list(AlquilerEquipo.EQUIPOS_DISPONIBLES.keys()), width=26)
        eq.set("laptop")
        eq.pack(padx=10, pady=(0, 4))
        self._srv_vars["tipo_equipo"] = eq

        tk.Label(f, text="Stock disponible", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(4, 1))
        stock = make_entry(f, width=28)
        stock.insert(0, "5")
        stock.pack(padx=10, pady=(0, 4))
        self._srv_vars["stock"] = stock

    def _build_opciones_asesoria(self):
        f = self._srv_opciones_frame
        tk.Label(f, text="Especialidad *", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(4, 1))
        esp = make_combo(f, list(AsesoriaEspecializada.ESPECIALIDADES.keys()), width=26)
        esp.set("tecnologico")
        esp.pack(padx=10, pady=(0, 4))
        self._srv_vars["especialidad"] = esp

        tk.Label(f, text="Nivel asesor", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(4, 1))
        niv = make_combo(f, list(AsesoriaEspecializada.NIVELES.keys()), width=26)
        niv.set("senior")
        niv.pack(padx=10, pady=(0, 4))
        self._srv_vars["nivel"] = niv

        tk.Label(f, text="Modalidad", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(4, 1))
        mod = make_combo(f, ["presencial", "virtual", "hibrido"], width=26)
        mod.set("presencial")
        mod.pack(padx=10, pady=(0, 4))
        self._srv_vars["modalidad"] = mod

    def _crear_servicio(self):
        try:
            nombre = self._srv_nombre.get().strip()
            tipo   = self._srv_tipo.get()

            if tipo == "Reserva de Sala":
                cap  = self._srv_vars["capacidad"].get()
                proy = self._srv_vars["proyector"].get()
                vid  = self._srv_vars["videoconferencia"].get()
                srv  = ReservaSala(nombre, cap, proy, vid)
            elif tipo == "Alquiler de Equipo":
                eq    = self._srv_vars["tipo_equipo"].get()
                stock = int(self._srv_vars["stock"].get() or "5")
                srv   = AlquilerEquipo(nombre, eq, stock)
            else:
                esp = self._srv_vars["especialidad"].get()
                niv = self._srv_vars["nivel"].get()
                mod = self._srv_vars["modalidad"].get()
                srv = AsesoriaEspecializada(nombre, esp, niv, mod)

            self.gestor_servicios.registrar(srv)
            self._listar_servicios()
            self._limpiar_form_servicio()
            self._set_status(f"✓ Servicio '{srv.nombre}' creado.")
            messagebox.showinfo("Éxito", f"Servicio creado:\n{srv.describir()}")
            self._refresh_dashboard()

        except ParametroServicioInvalidoError as e:
            logger.error("UI.Servicios", str(e))
            messagebox.showerror("Parámetro Inválido", str(e))
        except (ValueError, SoftwareFJError) as e:
            logger.error("UI.Servicios", str(e))
            messagebox.showerror("Error", str(e))
        except Exception as e:
            logger.critico("UI.Servicios", "Error inesperado", e)
            messagebox.showerror("Error Crítico", str(e))

    def _limpiar_form_servicio(self):
        self._srv_nombre.delete(0, "end")

    def _listar_servicios(self):
        for item in self._srv_tree.get_children():
            self._srv_tree.delete(item)
        try:
            for s in self.gestor_servicios.listar():
                disp = "✓ Sí" if s.disponible else "✗ No"
                self._srv_tree.insert("", "end", values=(
                    s.id, s.tipo_servicio(), s.nombre,
                    f"${s.precio_base:,.0f}", disp, s.usos
                ))
        except Exception as e:
            logger.error("UI", "Error listando servicios", e)

    def _toggle_disponibilidad(self):
        sel = self._srv_tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Seleccione un servicio.")
            return
        id_srv = str(self._srv_tree.item(sel[0])["values"][0])
        try:
            srv = self.gestor_servicios.buscar_por_id(id_srv)
            srv.disponible = not srv.disponible
            estado = "disponible" if srv.disponible else "no disponible"
            self._listar_servicios()
            self._set_status(f"Servicio '{srv.nombre}' marcado como {estado}.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _calcular_costo_dialog(self):
        sel = self._srv_tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Seleccione un servicio.")
            return
        id_srv = str(self._srv_tree.item(sel[0])["values"][0])
        try:
            srv = self.gestor_servicios.buscar_por_id(id_srv)
            win = tk.Toplevel(self.root)
            win.title(f"Calcular Costo — {srv.nombre}")
            win.configure(bg=C["bg_dark"])
            win.geometry("400x320")
            win.grab_set()

            tk.Label(win, text=f"💰 {srv.nombre}", font=FONT_HEAD,
                     fg=C["accent"], bg=C["bg_dark"]).pack(pady=(16, 4), padx=16, anchor="w")
            tk.Label(win, text=f"Tipo: {srv.tipo_servicio()} | Base: ${srv.precio_base:,.0f}/h",
                     font=FONT_SMALL, fg=C["text_dim"], bg=C["bg_dark"]).pack(padx=16, anchor="w")
            separator(win)

            for lbl, default_val, key in [("Horas:", "2", "horas"), ("Descuento %:", "0", "desc")]:
                row = tk.Frame(win, bg=C["bg_dark"])
                row.pack(fill="x", padx=16, pady=4)
                tk.Label(row, text=lbl, font=FONT_BODY, fg=C["text"],
                         bg=C["bg_dark"], width=14, anchor="w").pack(side="left")
                e = make_entry(row, width=10)
                e.insert(0, default_val)
                e.pack(side="left")
                if key == "horas":
                    e_horas = e
                else:
                    e_desc = e

            result_var = tk.StringVar(value="—")
            tk.Label(win, textvariable=result_var, font=("Segoe UI", 14, "bold"),
                     fg=C["success"], bg=C["bg_dark"]).pack(pady=12)

            def calcular():
                try:
                    horas = float(e_horas.get())
                    desc  = float(e_desc.get())
                    d = srv.calcular_costo_con_descuento(horas, descuento=desc)
                    msg = (f"Subtotal:         ${d['subtotal_bruto']:,.0f}\n"
                           f"Descuento ({desc:.0f}%): -${d['descuento_valor']:,.0f}\n"
                           f"IVA ({d['tasa_iva']}%):     +${d['iva']:,.0f}\n"
                           f"─────────────────────────\n"
                           f"TOTAL:            ${d['total']:,.0f}")
                    result_var.set(f"TOTAL: ${d['total']:,.0f}")
                    messagebox.showinfo("Desglose de Costo", msg, parent=win)
                except Exception as ex:
                    messagebox.showerror("Error", str(ex), parent=win)

            make_btn(win, "Calcular", calcular, color=C["accent"], width=16).pack(pady=8)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ════════════════════════════════════════════════════════════════════════
    # TAB: RESERVAS
    # ════════════════════════════════════════════════════════════════════════

    def _build_tab_reservas(self):
        p = self.tab_reservas
        tk.Label(p, text="Gestión de Reservas", font=FONT_TITLE,
                 fg=C["accent"], bg=C["bg_dark"]).pack(pady=(16, 4), padx=20, anchor="w")

        content = tk.Frame(p, bg=C["bg_dark"])
        content.pack(fill="both", expand=True, padx=20, pady=8)

        form = card_frame(content, padx=10)
        form.pack(side="left", fill="y", padx=(0, 10), ipadx=4)

        tk.Label(form, text="Nueva Reserva", font=FONT_HEAD,
                 fg=C["accent"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(12, 4))
        separator(form)

        # Ayuda visual: mostrar clientes y servicios disponibles
        tk.Label(form, text="(Use IDs de la pestaña Clientes/Servicios)",
                 font=("Segoe UI", 8), fg=C["text_dim"],
                 bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(0, 4))

        labels_keys = [
            ("ID Cliente *",       "res_cliente_id"),
            ("ID Servicio *",      "res_servicio_id"),
            ("Duración (horas) *", "res_duracion"),
            ("Personas/Cantidad",  "res_cantidad"),
            ("Notas",              "res_notas"),
        ]
        self._res_vars = {}
        for label, key in labels_keys:
            tk.Label(form, text=label, font=FONT_SMALL,
                     fg=C["text_dim"], bg=C["bg_card"]).pack(anchor="w", padx=10, pady=(5, 1))
            e = make_entry(form, width=28)
            e.pack(padx=10, pady=(0, 3))
            self._res_vars[key] = e

        chk_row = tk.Frame(form, bg=C["bg_card"])
        chk_row.pack(fill="x", padx=10, pady=4)
        self._res_urgente = tk.BooleanVar()
        self._res_seguro  = tk.BooleanVar()
        tk.Checkbutton(chk_row, text="Urgente (+30%)", variable=self._res_urgente,
                       bg=C["bg_card"], fg=C["text"], activebackground=C["bg_card"],
                       selectcolor=C["bg_input"], font=FONT_SMALL).pack(side="left")
        tk.Checkbutton(chk_row, text="Seguro (+5%)", variable=self._res_seguro,
                       bg=C["bg_card"], fg=C["text"], activebackground=C["bg_card"],
                       selectcolor=C["bg_input"], font=FONT_SMALL).pack(side="left", padx=8)

        btn_row = tk.Frame(form, bg=C["bg_card"])
        btn_row.pack(fill="x", padx=8, pady=8)
        make_btn(btn_row, "📅 Crear", self._crear_reserva,
                 color=C["success"], width=12).pack(side="left", padx=3)
        make_btn(btn_row, "🗑 Limpiar", self._limpiar_form_reserva,
                 color=C["bg_hover"], width=10).pack(side="left", padx=3)

        # Selector rápido desde lista
        tk.Label(form, text="─ Selección rápida ─", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(pady=(8, 2))
        make_btn(form, "📋 Copiar IDs seleccionados", self._copiar_ids_seleccionados,
                 color=C["bg_hover"], width=22, pady=4).pack(padx=10, pady=2)

        # Panel lista
        list_panel = card_frame(content)
        list_panel.pack(side="right", fill="both", expand=True)

        tk.Label(list_panel, text="Reservas del Sistema", font=FONT_HEAD,
                 fg=C["text"], bg=C["bg_card"]).pack(anchor="w", padx=12, pady=(10, 4))
        separator(list_panel)

        flt_row = tk.Frame(list_panel, bg=C["bg_card"])
        flt_row.pack(fill="x", padx=10, pady=6)
        tk.Label(flt_row, text="Filtrar:", font=FONT_SMALL,
                 fg=C["text_dim"], bg=C["bg_card"]).pack(side="left", padx=(0, 6))
        self._res_filtro = make_combo(flt_row,
            ["TODOS", "PENDIENTE", "CONFIRMADA", "EN_PROCESO", "COMPLETADA", "CANCELADA"],
            width=16)
        self._res_filtro.set("TODOS")
        self._res_filtro.pack(side="left")
        self._res_filtro.bind("<<ComboboxSelected>>", lambda e: self._listar_reservas())

        cols = ("ID", "Cliente", "Servicio", "Duración", "Estado", "Total", "Fecha")
        self._res_tree = self._make_tree(
            list_panel, cols, heights=[60, 120, 130, 60, 80, 80, 110]
        )

        act_row = tk.Frame(list_panel, bg=C["bg_card"])
        act_row.pack(fill="x", padx=10, pady=8)
        make_btn(act_row, "✅ Confirmar", self._confirmar_reserva,
                 color=C["success"], width=12).pack(side="left", padx=3)
        make_btn(act_row, "▶ Iniciar", self._iniciar_reserva,
                 color=C["accent"], width=10).pack(side="left", padx=3)
        make_btn(act_row, "✔ Completar", self._completar_reserva,
                 color=C["accent2"], width=11).pack(side="left", padx=3)
        make_btn(act_row, "❌ Cancelar", self._cancelar_reserva,
                 color=C["error"], width=10).pack(side="left", padx=3)
        make_btn(act_row, "🔄", self._listar_reservas,
                 color=C["bg_hover"], width=4).pack(side="left", padx=3)

    def _copiar_ids_seleccionados(self):
        """Copia IDs de cliente y servicio seleccionados en sus campos."""
        sel_cli = self._cli_tree.selection()
        sel_srv = self._srv_tree.selection()
        if sel_cli:
            id_cli = str(self._cli_tree.item(sel_cli[0])["values"][0])
            self._res_vars["res_cliente_id"].delete(0, "end")
            self._res_vars["res_cliente_id"].insert(0, id_cli)
        if sel_srv:
            id_srv = str(self._srv_tree.item(sel_srv[0])["values"][0])
            self._res_vars["res_servicio_id"].delete(0, "end")
            self._res_vars["res_servicio_id"].insert(0, id_srv)
        if not sel_cli and not sel_srv:
            messagebox.showinfo("Info",
                "Seleccione un cliente en la pestaña 'Clientes' y/o\n"
                "un servicio en la pestaña 'Servicios', luego vuelva aquí.")

    def _crear_reserva(self):
        try:
            id_cli   = self._res_vars["res_cliente_id"].get().strip().upper()
            id_srv   = self._res_vars["res_servicio_id"].get().strip().upper()
            dur_str  = self._res_vars["res_duracion"].get().strip()
            cant_str = self._res_vars["res_cantidad"].get().strip()
            notas    = self._res_vars["res_notas"].get().strip()
            urgente  = self._res_urgente.get()
            seguro   = self._res_seguro.get()

            if not id_cli or not id_srv:
                raise ValueError("Debe ingresar el ID del cliente y del servicio.")
            if not dur_str:
                raise DuracionInvalidaError("vacío")

            duracion = float(dur_str)
            cliente  = self.gestor_clientes.buscar_por_id(id_cli)
            servicio = self.gestor_servicios.buscar_por_id(id_srv)

            kwargs = {}
            if cant_str:
                try:
                    cant = int(cant_str)
                    kwargs["num_personas"]     = cant
                    kwargs["cantidad"]         = cant
                    kwargs["num_participantes"] = cant
                except ValueError:
                    pass
            if urgente:
                kwargs["urgente"] = True
            if seguro:
                kwargs["seguro"] = True

            reserva = self.gestor_reservas.crear(
                cliente, servicio, duracion, notas=notas, **kwargs
            )
            self._listar_reservas()
            self._limpiar_form_reserva()
            self._set_status(f"✓ Reserva {reserva.id} creada. Total: ${reserva.costo_total:,.0f}")
            messagebox.showinfo("Reserva Creada",
                f"Reserva creada exitosamente:\n\n{reserva.describir()}")
            self._refresh_dashboard()

        except ClienteNoEncontradoError as e:
            logger.error("UI.Reservas", str(e))
            messagebox.showerror("Cliente No Encontrado", str(e))
        except ServicioNoEncontradoError as e:
            logger.error("UI.Reservas", str(e))
            messagebox.showerror("Servicio No Encontrado", str(e))
        except ServicioNoDisponibleError as e:
            logger.error("UI.Reservas", str(e))
            messagebox.showerror("Servicio No Disponible", str(e))
        except ReservaDuplicadaError as e:
            logger.error("UI.Reservas", str(e))
            messagebox.showerror("Reserva Duplicada", str(e))
        except DuracionInvalidaError as e:
            logger.error("UI.Reservas", str(e))
            messagebox.showerror("Duración Inválida", str(e))
        except CapacidadExcedidaError as e:
            logger.error("UI.Reservas", str(e))
            messagebox.showerror("Capacidad Excedida", str(e))
        except (ValueError, SoftwareFJError) as e:
            logger.error("UI.Reservas", str(e))
            messagebox.showerror("Error", str(e))
        except Exception as e:
            logger.critico("UI.Reservas", "Error inesperado", e)
            messagebox.showerror("Error Crítico", str(e))

    def _limpiar_form_reserva(self):
        for e in self._res_vars.values():
            e.delete(0, "end")
        self._res_urgente.set(False)
        self._res_seguro.set(False)

    def _listar_reservas(self):
        for item in self._res_tree.get_children():
            self._res_tree.delete(item)
        try:
            filtro = self._res_filtro.get()
            estado_filtro = None if filtro == "TODOS" else filtro
            for r in self.gestor_reservas.listar(estado=estado_filtro):
                costo = f"${r.costo_total:,.0f}" if r.costo_total else "N/D"
                self._res_tree.insert("", "end", values=(
                    r.id,
                    r.cliente.nombre[:18],
                    r.servicio.nombre[:18],
                    f"{r.duracion_horas}h",
                    r.estado,
                    costo,
                    r.fecha_creacion.strftime("%m/%d %H:%M")
                ))
        except Exception as e:
            logger.error("UI", "Error listando reservas", e)

    def _accion_reserva(self, accion: str):
        sel = self._res_tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Seleccione una reserva.")
            return
        id_res = str(self._res_tree.item(sel[0])["values"][0])
        try:
            reserva = self.gestor_reservas.buscar_por_id(id_res)
            if accion == "confirmar":
                reserva.confirmar()
                msg = f"Reserva {id_res} confirmada."
            elif accion == "iniciar":
                reserva.iniciar_servicio()
                msg = f"Servicio de reserva {id_res} iniciado."
            elif accion == "completar":
                reserva.completar()
                msg = f"Reserva {id_res} completada. Total: ${reserva.costo_total:,.0f}"
            elif accion == "cancelar":
                reserva.cancelar("Cancelada por usuario")
                msg = f"Reserva {id_res} cancelada."
            else:
                msg = "Acción desconocida."
            self._listar_reservas()
            self._set_status(msg)
            messagebox.showinfo("Operación Exitosa", msg)
            self._refresh_dashboard()
        except EstadoReservaInvalidoError as e:
            logger.error("UI.Reservas", str(e))
            messagebox.showerror("Estado Inválido", str(e))
        except ReservaNoEncontradaError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            logger.error("UI.Reservas", str(e))
            messagebox.showerror("Error", str(e))

    def _confirmar_reserva(self):  self._accion_reserva("confirmar")
    def _iniciar_reserva(self):    self._accion_reserva("iniciar")
    def _completar_reserva(self):  self._accion_reserva("completar")
    def _cancelar_reserva(self):   self._accion_reserva("cancelar")

    # ════════════════════════════════════════════════════════════════════════
    # TAB: LOGS
    # ════════════════════════════════════════════════════════════════════════

    def _build_tab_logs(self):
        p = self.tab_logs
        tk.Label(p, text="Registro de Eventos y Errores", font=FONT_TITLE,
                 fg=C["accent"], bg=C["bg_dark"]).pack(pady=(16, 4), padx=20, anchor="w")
        tk.Label(p,
                 text=f"Archivo: {os.path.abspath(logger._log_path)}",
                 font=FONT_SMALL, fg=C["text_dim"],
                 bg=C["bg_dark"]).pack(padx=20, anchor="w")

        btn_row = tk.Frame(p, bg=C["bg_dark"])
        btn_row.pack(fill="x", padx=20, pady=8)
        make_btn(btn_row, "🔄 Recargar",    self._recargar_logs,
                 color=C["accent"],   width=12).pack(side="left", padx=4)
        make_btn(btn_row, "🗑 Limpiar Vista", self._limpiar_vista_logs,
                 color=C["bg_hover"], width=14).pack(side="left", padx=4)

        log_frame = card_frame(p)
        log_frame.pack(fill="both", expand=True, padx=20, pady=4)

        self._log_text = tk.Text(
            log_frame,
            bg=C["bg_card"], fg=C["text"],
            font=FONT_MONO, relief="flat",
            wrap="none", state="disabled"
        )
        self._log_text.tag_configure("INFO",    foreground=C["text_dim"])
        self._log_text.tag_configure("WARNING", foreground=C["warning"])
        self._log_text.tag_configure("ERROR",   foreground=C["error"])
        self._log_text.tag_configure("CRITICO", foreground="#FF0000")
        self._log_text.tag_configure("EXITO",   foreground=C["success"])

        scroll_y = tk.Scrollbar(log_frame, command=self._log_text.yview,
                                bg=C["bg_card"], troughcolor=C["border"])
        scroll_x = tk.Scrollbar(log_frame, orient="horizontal",
                                command=self._log_text.xview,
                                bg=C["bg_card"], troughcolor=C["border"])
        self._log_text.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        scroll_y.pack(side="right",  fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self._log_text.pack(fill="both", expand=True, padx=6, pady=6)

    def _recargar_logs(self):
        contenido = logger.leer_logs_archivo(300)
        self._log_text.config(state="normal")
        self._log_text.delete("1.0", "end")
        for linea in contenido.splitlines(keepends=True):
            tag = "INFO"
            if "[WARNING" in linea:  tag = "WARNING"
            elif "[ERROR"  in linea: tag = "ERROR"
            elif "[CRITICO" in linea: tag = "CRITICO"
            elif "[EXITO"  in linea: tag = "EXITO"
            self._log_text.insert("end", linea, tag)
        self._log_text.see("end")
        self._log_text.config(state="disabled")

    def _limpiar_vista_logs(self):
        self._log_text.config(state="normal")
        self._log_text.delete("1.0", "end")
        self._log_text.config(state="disabled")

    # ── Utilidad: Treeview estilizado ───────────────────────────────────────

    def _make_tree(self, parent, columns, heights=None):
        """
        Crea un Treeview con scrollbar dentro de un frame contenedor
        y lo agrega al parent con pack(fill='both', expand=True).
        Retorna el Treeview para poder insertar/eliminar filas.
        """
        style = ttk.Style()
        style.configure("Dark.Treeview",
            background=C["bg_card"], foreground=C["text"],
            fieldbackground=C["bg_card"],
            rowheight=26, borderwidth=0,
            font=FONT_BODY
        )
        style.configure("Dark.Treeview.Heading",
            background=C["bg_hover"], foreground=C["accent"],
            borderwidth=0, font=FONT_BTN
        )
        style.map("Dark.Treeview",
            background=[("selected", C["accent"])],
            foreground=[("selected", C["bg_dark"])]
        )

        frame = tk.Frame(parent, bg=C["bg_card"])
        frame.pack(fill="both", expand=True, padx=10, pady=4)  # <- frame es el que se packea

        tree = ttk.Treeview(frame, columns=columns, show="headings",
                            style="Dark.Treeview")
        for i, col in enumerate(columns):
            w = heights[i] if heights and i < len(heights) else 80
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="w")

        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return tree

    # ════════════════════════════════════════════════════════════════════════
    # SIMULACIÓN DE 10+ OPERACIONES
    # ════════════════════════════════════════════════════════════════════════

    def _simular_operaciones_iniciales(self):
        """
        Simula 14 operaciones completas: registros válidos e inválidos,
        servicios, reservas, transiciones de estado y errores controlados.
        """
        logger.info("Sistema", "═══ INICIO DE SIMULACIÓN DE OPERACIONES ═══")

        # ── OP 1: Registro de clientes válidos ─────────────────────────────
        clientes_ok = []
        datos_clientes = [
            ("Ana García López",   "ana.garcia@empresa.co",     "+57 310 1234567", "Empresa ABC",    "vip"),
            ("Carlos Mendoza",     "cmendoza@correo.com",        "+57 315 9876543", "",               "natural"),
            ("Inversiones XYZ",    "contacto@inversionesxyz.co", "57 312 4567890",  "Inv. XYZ Ltda", "juridico"),
            ("María Torres",       "mtorres@gmail.com",          "+57 318 1112233", "",               "natural"),
        ]
        for datos in datos_clientes:
            try:
                c = self.gestor_clientes.registrar(*datos)
                clientes_ok.append(c)
                logger.exito("Simulacion", f"OP-1 Registro cliente OK: {c.nombre}")
            except SoftwareFJError as e:
                logger.error("Simulacion", "Error registro cliente", e)

        # ── OP 2: Cliente con email inválido ────────────────────────────────
        try:
            self.gestor_clientes.registrar("Pedro Inválido", "email_invalido", "123", "", "natural")
        except DatosClienteInvalidosError as e:
            logger.warning("Simulacion", f"OP-2 Cliente inválido capturado: {e}")

        # ── OP 3: Cliente duplicado ──────────────────────────────────────────
        try:
            self.gestor_clientes.registrar("Ana Duplicada", "ana.garcia@empresa.co", "+57 310 0000000")
        except ClienteDuplicadoError as e:
            logger.warning("Simulacion", f"OP-3 Duplicado capturado: {e}")

        # ── OP 4: Creación de servicios válidos ──────────────────────────────
        servicios_ok = []
        try:
            s1 = ReservaSala("Sala Ejecutiva A",  "grande",   True,  True)
            s2 = ReservaSala("Sala Pequeña B",    "pequeña",  True,  False)
            s3 = AlquilerEquipo("Laptops Premium", "laptop",   8)
            s4 = AlquilerEquipo("Proyectores HD",  "proyector", 3)
            s5 = AsesoriaEspecializada("Asesoría Legal",  "juridico",    "experto", "presencial")
            s6 = AsesoriaEspecializada("Consultoría TI",  "tecnologico", "senior",  "virtual")
            for s in [s1, s2, s3, s4, s5, s6]:
                self.gestor_servicios.registrar(s)
                servicios_ok.append(s)
                logger.exito("Simulacion", f"OP-4 Servicio creado: {s.nombre}")
        except SoftwareFJError as e:
            logger.error("Simulacion", "Error creando servicios", e)

        # ── OP 5: Servicio con tipo_equipo inválido ──────────────────────────
        try:
            AlquilerEquipo("Equipo Inválido", "computador_inexistente", 5)
        except ParametroServicioInvalidoError as e:
            logger.warning("Simulacion", f"OP-5 Parámetro inválido capturado: {e}")

        # ── OP 6-10: Reservas válidas ─────────────────────────────────────────
        reservas_ok = []
        if clientes_ok and servicios_ok:
            reservas_cfg = [
                (clientes_ok[0], servicios_ok[0], 3.0, {"num_personas": 15}),
                (clientes_ok[1], servicios_ok[2], 2.0, {"cantidad": 3}),
                (clientes_ok[2], servicios_ok[4], 2.0, {"num_participantes": 5}),
                (clientes_ok[3], servicios_ok[1], 1.5, {"num_personas": 3}),
                (clientes_ok[0], servicios_ok[5], 1.0, {"urgente": True}),
            ]
            for cli, srv, dur, kwargs in reservas_cfg:
                try:
                    r = self.gestor_reservas.crear(cli, srv, dur, **kwargs)
                    reservas_ok.append(r)
                    logger.exito("Simulacion", f"OP-6..10 Reserva creada: {r.id}")
                except SoftwareFJError as e:
                    logger.error("Simulacion", "Error creando reserva", e)

            # Confirmar primeras 3
            for r in reservas_ok[:3]:
                try:
                    r.confirmar()
                    logger.exito("Simulacion", f"Reserva confirmada: {r.id}")
                except EstadoReservaInvalidoError as e:
                    logger.error("Simulacion", str(e))

            # Completar la primera
            if reservas_ok:
                try:
                    reservas_ok[0].iniciar_servicio()
                    reservas_ok[0].completar()
                    logger.exito("Simulacion", f"OP Reserva completada: {reservas_ok[0].id}")
                except EstadoReservaInvalidoError as e:
                    logger.error("Simulacion", str(e))

            # Cancelar la cuarta
            if len(reservas_ok) > 3:
                try:
                    reservas_ok[3].cancelar("Cancelación de prueba")
                    logger.exito("Simulacion", f"OP Reserva cancelada: {reservas_ok[3].id}")
                except EstadoReservaInvalidoError as e:
                    logger.error("Simulacion", str(e))

        # ── OP 11: Duración inválida ──────────────────────────────────────────
        if clientes_ok and servicios_ok:
            try:
                self.gestor_reservas.crear(clientes_ok[0], servicios_ok[0], 50.0)
            except DuracionInvalidaError as e:
                logger.warning("Simulacion", f"OP-11 Duración inválida capturada: {e}")

        # ── OP 12: Servicio no disponible ─────────────────────────────────────
        if clientes_ok and servicios_ok:
            try:
                servicios_ok[-1].disponible = False
                self.gestor_reservas.crear(clientes_ok[0], servicios_ok[-1], 2.0)
            except ServicioNoDisponibleError as e:
                logger.warning("Simulacion", f"OP-12 Servicio no disponible: {e}")
            finally:
                servicios_ok[-1].disponible = True

        # ── OP 13: Capacidad excedida ─────────────────────────────────────────
        if clientes_ok and len(servicios_ok) > 1:
            try:
                self.gestor_reservas.crear(clientes_ok[0], servicios_ok[1], 2.0, num_personas=20)
            except (CapacidadExcedidaError, SoftwareFJError) as e:
                logger.warning("Simulacion", f"OP-13 Capacidad excedida capturada: {e}")

        # ── OP 14: Descuento inválido ─────────────────────────────────────────
        if servicios_ok:
            try:
                servicios_ok[0].calcular_costo_con_descuento(2.0, descuento=150.0)
            except DescuentoInvalidoError as e:
                logger.warning("Simulacion", f"OP-14 Descuento inválido capturado: {e}")

        logger.info("Sistema", "═══ SIMULACIÓN COMPLETADA: 14 operaciones ═══")
        self.root.after(500, self._post_simulacion)

    def _post_simulacion(self):
        self._listar_clientes()
        self._listar_servicios()
        self._listar_reservas()
        self._refresh_dashboard()
        self._recargar_logs()
        self._set_status("✓ Sistema cargado — 14 operaciones simuladas correctamente.")

    def _on_close(self):
        logger.cerrar_sesion()
        self.root.destroy()


# ── Entry Point ──────────────────────────────────────────────────────────────

def main():
    root = tk.Tk()
    try:
        app = SoftwareFJApp(root)
        root.mainloop()
    except Exception as e:
        logger.critico("Main", "Error crítico en la aplicación", e)
        messagebox.showerror("Error Crítico",
            f"Error crítico al iniciar la aplicación:\n{e}")
        raise


if __name__ == "__main__":
    main()
