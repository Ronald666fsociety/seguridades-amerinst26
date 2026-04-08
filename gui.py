import customtkinter as ctk
from tkinter import ttk, messagebox
import datetime
import re
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from database import Database
from reports import export_excel, export_pdf

# UI Theme Colors (Catppuccin inspired)
COLORS = {
    "bg": "#1e1e2e",
    "sidebar": "#181825",
    "card": "#313244",
    "accent": "#89b4fa",
    "success": "#a6e3a1",
    "warning": "#f9e2af",
    "error": "#f38ba8",
    "text": "#cdd6f4",
    "text_dark": "#11111b"
}

class AttendanceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.db = Database()
        
        self.title("SISTEMA DE ASISTENCIA PROFESIONAL V2")
        self.geometry("1100x750")
        ctk.set_appearance_mode("dark")
        
        # Validation commands
        self.vcmd_digit = (self.register(self.validate_digits), '%P')
        self.vcmd_alpha = (self.register(self.validate_alpha), '%P')

        # Grid Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=COLORS["sidebar"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="SIS ASISTENCIA\nAMERINST 2026", 
                                       font=ctk.CTkFont(size=18, weight="bold"), justify="center")
        self.logo_label.pack(pady=30)

        self.btn_dash = self.create_nav_btn("PANEL PRINCIPAL", self.show_dashboard)
        self.btn_stats = self.create_nav_btn("ESTADÍSTICAS", self.show_statistics)
        self.btn_reports = self.create_nav_btn("REPORTES", self.show_reports)

        # Main Area
        self.main_content = ctk.CTkFrame(self, fg_color="transparent")
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        self.show_dashboard()

    def create_nav_btn(self, text, command):
        btn = ctk.CTkButton(self.sidebar, text=text, command=command, 
                            height=45, corner_radius=10, 
                            fg_color="transparent", hover_color=COLORS["card"],
                            anchor="w")
        btn.pack(pady=5, padx=15, fill="x")
        return btn

    def clear_main(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()

    # --- VALIDATION LOGIC ---
    def validate_digits(self, P):
        if P == "" or P.isdigit():
            return True
        return False

    def validate_alpha(self, P):
        # Letters and spaces only
        if P == "" or re.match(r"^[a-zA-Z\s]*$", P):
            return True
        return False

    def force_upper(self, var):
        # Callback to force uppercase
        content = var.get()
        upper_content = content.upper()
        if content != upper_content:
            var.set(upper_content)

    # --- PANELS ---

    def show_dashboard(self):
        self.clear_main()
        
        header = ctk.CTkLabel(self.main_content, text="REGISTRO DE PERSONAL", font=ctk.CTkFont(size=28, weight="bold"))
        header.pack(pady=(0, 25))

        # Entrance Card
        card = ctk.CTkFrame(self.main_content, corner_radius=20, fg_color=COLORS["card"])
        card.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(card, text="INGRESE CARNET", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20, 5))
        
        self.carnet_var = ctk.StringVar()
        self.carnet_var.trace_add("write", lambda *a: self.force_upper(self.carnet_var))
        self.carnet_var.trace_add("write", self.on_carnet_change)
        
        self.entry_carnet = ctk.CTkEntry(card, textvariable=self.carnet_var, width=350, height=50,
                                          placeholder_text="SOLO NÚMEROS", 
                                          font=ctk.CTkFont(size=22), 
                                          validate='key', validatecommand=self.vcmd_digit)
        self.entry_carnet.pack(pady=15)
        self.entry_carnet.focus()

        self.result_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.result_frame.pack(pady=20, fill="x")

        # Table
        ctk.CTkLabel(self.main_content, text="HISTORIAL RECIENTE", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(30, 10))
        self.create_table()
        self.update_table()

    def on_carnet_change(self, *args):
        for widget in self.result_frame.winfo_children():
            widget.destroy()
            
        carnet = self.carnet_var.get().strip()
        if not carnet: return

        persona = self.db.get_persona(carnet)
        inner = ctk.CTkFrame(self.result_frame, fg_color="transparent")
        inner.pack(expand=True)

        if persona:
            ctk.CTkLabel(inner, text=f"PERSONAL: {persona[0]}", font=ctk.CTkFont(size=22, weight="bold"), 
                         text_color=COLORS["success"]).pack(pady=5)
            
            btn_box = ctk.CTkFrame(inner, fg_color="transparent")
            btn_box.pack(pady=15)
            
            ctk.CTkButton(btn_box, text="MARCAR INGRESO", fg_color="#10b981", hover_color="#059669",
                          height=45, width=180, font=ctk.CTkFont(weight="bold"),
                          command=lambda: self.register_attendance(carnet, "INGRESO")).pack(side="left", padx=15)
            
            ctk.CTkButton(btn_box, text="MARCAR SALIDA", fg_color="#f59e0b", hover_color="#d97706",
                          height=45, width=180, font=ctk.CTkFont(weight="bold"),
                          command=lambda: self.register_attendance(carnet, "SALIDA")).pack(side="left", padx=15)
        else:
            ctk.CTkLabel(inner, text="NUEVO REGISTRO DETECTADO", text_color=COLORS["warning"], 
                         font=ctk.CTkFont(weight="bold")).pack()
            
            self.name_var = ctk.StringVar()
            self.name_var.trace_add("write", lambda *a: self.force_upper(self.name_var))
            
            self.entry_name = ctk.CTkEntry(inner, textvariable=self.name_var, placeholder_text="NOMBRE COMPLETO (SÓLO LETRAS)", 
                                           width=400, height=45, validate='key', validatecommand=self.vcmd_alpha)
            self.entry_name.pack(pady=15)
            
            ctk.CTkButton(inner, text="REGISTRAR PERSONA", fg_color=COLORS["accent"], 
                          height=45, width=200, font=ctk.CTkFont(weight="bold"),
                          command=lambda: self.register_new_person(carnet)).pack()

    def register_new_person(self, carnet):
        nombre = self.name_var.get().strip()
        if not nombre or len(nombre) < 3:
            messagebox.showwarning("ERROR", "INGRESE UN NOMBRE VÁLIDO.")
            return
        
        if self.db.add_persona(carnet, nombre):
            self.on_carnet_change()
        else:
            messagebox.showerror("ERROR", "FALLO AL GUARDAR.")

    def register_attendance(self, carnet, tipo):
        ts = self.db.add_registro(carnet, tipo)
        self.carnet_var.set("")
        self.update_table()
        messagebox.showinfo("ÉXITO", f"{tipo} REGISTRADO CORRECTAMENTE.")

    def create_table(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background=COLORS["card"], foreground="white", 
                        fieldbackground=COLORS["card"], borderwidth=0, rowheight=35)
        style.configure("Treeview.Heading", background=COLORS["sidebar"], foreground="white", relief="flat")
        style.map("Treeview", background=[('selected', COLORS["accent"])])

        table_frame = ctk.CTkFrame(self.main_content, corner_radius=15, fg_color=COLORS["card"])
        table_frame.pack(fill="both", expand=True, padx=5, pady=5)

        self.tree = ttk.Treeview(table_frame, columns=("Nombre", "Carnet", "Hora", "Tipo"), show="headings")
        self.tree.heading("Nombre", text="NOMBRE COMPLETO")
        self.tree.heading("Carnet", text="CARNET")
        self.tree.heading("Hora", text="FECHA Y HORA")
        self.tree.heading("Tipo", text="TIPO")
        
        self.tree.column("Nombre", width=350, anchor="w", stretch=True)
        self.tree.column("Carnet", width=150, anchor="center")
        self.tree.column("Hora", width=250, anchor="center")
        self.tree.column("Tipo", width=120, anchor="center")
        
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

    def update_table(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        for reg in self.db.get_last_registros(): self.tree.insert("", "end", values=reg)

    # --- STATISTICS PANEL ---

    def show_statistics(self):
        self.clear_main()
        
        header = ctk.CTkLabel(self.main_content, text="ANÁLISIS DE CONCURRENCIA", font=ctk.CTkFont(size=28, weight="bold"))
        header.pack(pady=(0, 20))

        frame_plot = ctk.CTkFrame(self.main_content, fg_color=COLORS["card"], corner_radius=20)
        frame_plot.pack(fill="both", expand=True, padx=10, pady=10)

        # Matplotlib Plot logic
        stats = self.db.get_stats_por_dia() # List of (day_index, count)
        days = ["DOM", "LUN", "MAR", "MIE", "JUE", "VIE", "SAB"]
        counts = [0] * 7
        for d, c in stats:
            counts[int(d)] = c

        fig, ax = plt.subplots(figsize=(8, 5), facecolor=COLORS["card"])
        ax.bar(days, counts, color=COLORS["accent"], edgecolor="white")
        ax.set_facecolor(COLORS["card"])
        ax.tick_params(axis='x', colors='white')
        ax.tick_params(axis='y', colors='white')
        ax.set_title("DÍAS DE MAYOR AFLUENCIA", color="white", weight="bold", fontsize=14)
        
        for i, v in enumerate(counts):
            ax.text(i, v + 0.2, str(v), color='white', ha='center', weight='bold')

        canvas = FigureCanvasTkAgg(fig, master=frame_plot)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=20)

    # --- REPORTS PANEL ---

    def show_reports(self):
        self.clear_main()
        
        header = ctk.CTkLabel(self.main_content, text="REPORTES PROFESIONALES", font=ctk.CTkFont(size=28, weight="bold"))
        header.pack(pady=(0, 25))

        card = ctk.CTkFrame(self.main_content, corner_radius=20, fg_color=COLORS["card"], height=300)
        card.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(card, text="SELECCIONE RANGO DE FECHAS", font=ctk.CTkFont(weight="bold")).pack(pady=20)
        
        grid = ctk.CTkFrame(card, fg_color="transparent")
        grid.pack(pady=10)

        today = datetime.date.today().strftime("%Y-%m-%d")
        
        ctk.CTkLabel(grid, text="DESDE:").grid(row=0, column=0, padx=10)
        self.f_inicio = ctk.CTkEntry(grid, width=150, placeholder_text="AAAA-MM-DD")
        self.f_inicio.insert(0, today)
        self.f_inicio.grid(row=0, column=1, padx=10)

        ctk.CTkLabel(grid, text="HASTA:").grid(row=0, column=2, padx=10)
        self.f_fin = ctk.CTkEntry(grid, width=150, placeholder_text="AAAA-MM-DD")
        self.f_fin.insert(0, today)
        self.f_fin.grid(row=0, column=3, padx=10)

        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.pack(pady=40)

        ctk.CTkButton(actions, text="EXPORTAR EXCEL", fg_color="#059669", height=50, width=200, font=ctk.CTkFont(weight="bold"),
                      command=lambda: self.run_export("excel")).pack(side="left", padx=15)
        
        ctk.CTkButton(actions, text="EXPORTAR PDF", fg_color="#dc2626", height=50, width=200, font=ctk.CTkFont(weight="bold"),
                      command=lambda: self.run_export("pdf")).pack(side="left", padx=15)

    def run_export(self, fmt):
        start, end = self.f_inicio.get(), self.f_fin.get()
        data = self.db.get_reporte_data(start, end)
        if not data:
            messagebox.showinfo("AVISO", "NO HAY DATOS EN ESTE RANGO.")
            return

        try:
            name = f"REPORTE_{fmt.upper()}_{datetime.datetime.now().strftime('%Y%H%M%S')}"
            path = export_excel(data, f"{name}.xlsx") if fmt == "excel" else export_pdf(data, f"{name}.pdf")
            messagebox.showinfo("ÉXITO", f"REPORTE GENERADO:\n{path}")
        except Exception as e:
            messagebox.showerror("ERROR", str(e))

if __name__ == "__main__":
    app = AttendanceApp()
    app.mainloop()
