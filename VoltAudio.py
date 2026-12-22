import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import json
import shutil
import tempfile
import tomllib
from datetime import datetime

APP_NAME = "VOLT AUDIO"
CONFIG_PATH = Path.home() / "FlexASIO.toml"
BG, PANEL, PANEL_ALT = "#101114", "#1A1C21", "#23262D"
RED, RED_HOVER, WHITE, MUTED, GREEN = "#E32636", "#FF3949", "#F4F4F5", "#A1A1AA", "#39C77A"
INPUT_DEVICE = "Línea (USB Audio Device)"
OUTPUT_DEVICE = "Altavoces (USB Audio Device)"
VALID_BUFFERS = ("128", "256", "512", "1024")
VALID_LATENCIES = ("0.003", "0.005", "0.010", "0.020")


class VoltAudioApp:
    def __init__(self, root):
        self.root = root
        root.title("VOLT AUDIO")
        root.geometry("650x650")
        root.minsize(580, 600)
        root.configure(bg=BG)
        root.option_add("*Font", ("Segoe UI", 10))
        self.buffer_var = tk.StringVar(value="128")
        self.input_var = tk.StringVar(value=INPUT_DEVICE)
        self.output_var = tk.StringVar(value=OUTPUT_DEVICE)
        self.latency_var = tk.StringVar(value="0.010")
        self.status_var = tk.StringVar(value="Preparado para configurar tu Gadnic.")
        self._style()
        self._build()
        self.load_existing()

    def _style(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("Volt.TCombobox", fieldbackground=PANEL_ALT, background=PANEL_ALT,
                    foreground=WHITE, arrowcolor=RED, bordercolor=PANEL_ALT,
                    lightcolor=PANEL_ALT, darkcolor=PANEL_ALT, padding=8)
        s.map("Volt.TCombobox", fieldbackground=[("readonly", PANEL_ALT)],
              foreground=[("readonly", WHITE)])

    def card(self, parent):
        return tk.Frame(parent, bg=PANEL, highlightthickness=1, highlightbackground="#30333B")

    def _build(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=28, pady=(24, 16))
        logo = tk.Frame(header, bg=RED, width=48, height=48)
        logo.pack(side="left")
        logo.pack_propagate(False)
        tk.Label(logo, text="V", bg=RED, fg=WHITE, font=("Segoe UI", 27, "bold")).pack(expand=True)
        name = tk.Frame(header, bg=BG)
        name.pack(side="left", padx=13)
        tk.Label(name, text="VOLT AUDIO", bg=BG, fg=WHITE, font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(name, text="CONTROL CENTER  /  FLEXASIO", bg=BG, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.dot = tk.Label(header, text="● READY", bg=BG, fg=GREEN, font=("Segoe UI", 9, "bold"))
        self.dot.pack(side="right")

        hero = self.card(self.root)
        hero.pack(fill="x", padx=28, pady=8)
        tk.Label(hero, text="BUFFER SIZE", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18, pady=(16, 0))
        row = tk.Frame(hero, bg=PANEL)
        row.pack(fill="x", padx=18, pady=(3, 4))
        tk.Label(row, textvariable=self.buffer_var, bg=PANEL, fg=RED,
                 font=("Segoe UI", 34, "bold")).pack(side="left")
        tk.Label(row, text=" SAMPLES", bg=PANEL, fg=WHITE,
                 font=("Segoe UI", 10, "bold")).pack(side="left", pady=(13, 0))
        tk.Label(hero, text="Seleccioná el tamaño de buffer", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=18, pady=(0, 8))
        choices = tk.Frame(hero, bg=PANEL)
        choices.pack(fill="x", padx=18, pady=(0, 16))
        self.buffer_buttons = {}
        for value in VALID_BUFFERS:
            b = tk.Button(choices, text=value, command=lambda v=value: self.select_buffer(v),
                          bg=PANEL_ALT, fg=WHITE, activebackground=RED_HOVER,
                          activeforeground=WHITE, relief="flat", bd=0, padx=18, pady=9,
                          font=("Segoe UI", 10, "bold"), cursor="hand2")
            b.pack(side="left", padx=(0, 8))
            self.buffer_buttons[value] = b

        devices = self.card(self.root)
        devices.pack(fill="x", padx=28, pady=8)
        tk.Label(devices, text="DISPOSITIVOS DE AUDIO", bg=PANEL, fg=WHITE,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(16, 12))
        tk.Label(devices, text="ENTRADA", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18)
        ttk.Combobox(devices, textvariable=self.input_var, values=[INPUT_DEVICE],
                     state="readonly", style="Volt.TCombobox").pack(fill="x", padx=18, pady=(5, 12))
        tk.Label(devices, text="SALIDA", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18)
        ttk.Combobox(devices, textvariable=self.output_var, values=[OUTPUT_DEVICE],
                     state="readonly", style="Volt.TCombobox").pack(fill="x", padx=18, pady=(5, 17))

        settings = self.card(self.root)
        settings.pack(fill="x", padx=28, pady=8)
        tk.Label(settings, text="AJUSTES DEL MOTOR", bg=PANEL, fg=WHITE,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(15, 10))
        line = tk.Frame(settings, bg=PANEL)
        line.pack(fill="x", padx=18, pady=(0, 15))
        tk.Label(line, text="Latencia sugerida", bg=PANEL, fg=MUTED).pack(side="left")
        ttk.Combobox(line, textvariable=self.latency_var, values=VALID_LATENCIES,
                     state="readonly", width=10, style="Volt.TCombobox").pack(side="right")
        tk.Label(settings, text="Backend: Windows WASAPI  •  Modo compartido",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", padx=18, pady=(0, 14))

        actions = tk.Frame(self.root, bg=BG)
        actions.pack(fill="x", padx=28, pady=(14, 8))
        tk.Button(actions, text="APLICAR CONFIGURACIÓN", command=self.apply, bg=RED, fg=WHITE,
                  activebackground=RED_HOVER, activeforeground=WHITE, relief="flat", bd=0,
                  padx=18, pady=13, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(side="left", fill="x", expand=True)
        tk.Button(actions, text="RECARGAR", command=self.load_existing, bg=PANEL_ALT, fg=WHITE,
                  activebackground="#343842", activeforeground=WHITE, relief="flat", bd=0,
                  padx=18, pady=13, font=("Segoe UI", 9, "bold"), cursor="hand2").pack(side="left", padx=(10, 0))
        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=28, pady=(8, 18))
        tk.Label(footer, textvariable=self.status_var, bg=BG, fg=MUTED,
                 font=("Segoe UI", 8), wraplength=580, justify="left").pack(anchor="w")
        tk.Label(footer, text="VOLT AUDIO  •  CONFIGURATION UTILITY  •  V1.0",
                 bg=BG, fg="#666A73", font=("Segoe UI", 7, "bold")).pack(anchor="e", pady=(8, 0))
        self.refresh_buttons()

    def select_buffer(self, value):
        if value not in VALID_BUFFERS:
            return
        self.buffer_var.set(value)
        self.refresh_buttons()
        self.status_var.set(f"Buffer seleccionado: {value} samples. Presioná APLICAR CONFIGURACIÓN para guardarlo.")
        self.dot.configure(text="● PENDING", fg="#F2B84B")

    def refresh_buttons(self):
        for value, button in self.buffer_buttons.items():
            button.configure(bg=RED if value == self.buffer_var.get() else PANEL_ALT)

    def load_existing(self):
        if not CONFIG_PATH.exists():
            self.status_var.set(f"No se encontró {CONFIG_PATH.name}. Se creará al aplicar.")
            self.dot.configure(text="● NOT CONFIGURED", fg="#F2B84B")
            self.refresh_buttons()
            return
        try:
            with CONFIG_PATH.open("rb") as config_file:
                data = tomllib.load(config_file)
            buffer_value = str(data.get("bufferSizeSamples", ""))
            if buffer_value in VALID_BUFFERS:
                self.buffer_var.set(buffer_value)
            input_device = data.get("input", {}).get("device")
            output_device = data.get("output", {}).get("device")
            if input_device == INPUT_DEVICE:
                self.input_var.set(INPUT_DEVICE)
            if output_device == OUTPUT_DEVICE:
                self.output_var.set(OUTPUT_DEVICE)
            latency = data.get("input", {}).get("suggestedLatencySeconds")
            if latency is None:
                latency = data.get("output", {}).get("suggestedLatencySeconds")
            if latency is not None:
                latency_text = f"{float(latency):.3f}"
                if latency_text in VALID_LATENCIES:
                    self.latency_var.set(latency_text)
            self.status_var.set(f"Configuración leída desde {CONFIG_PATH}. Revisá los valores y aplicalos si hiciste cambios.")
            self.dot.configure(text="● CONFIG FOUND", fg=GREEN)
        except Exception as exc:
            self.status_var.set(f"El archivo existe, pero no se pudo interpretar como TOML válido: {exc}")
            self.dot.configure(text="● CONFIG ERROR", fg="#F2B84B")
        self.refresh_buttons()

    def apply(self):
        buffer_value = self.buffer_var.get()
        latency = self.latency_var.get()
        input_device = self.input_var.get().strip()
        output_device = self.output_var.get().strip()
        if buffer_value not in VALID_BUFFERS:
            messagebox.showerror(APP_NAME, "Seleccioná un tamaño de buffer válido.")
            return
        if latency not in VALID_LATENCIES:
            messagebox.showerror(APP_NAME, "Seleccioná una latencia sugerida válida.")
            return
        if not input_device or not output_device:
            messagebox.showerror(APP_NAME, "Falta seleccionar el dispositivo de entrada o salida.")
            return

        # JSON string quoting is compatible with TOML basic strings and safely escapes names.
        content = (
            'backend = "Windows WASAPI"\n'
            f'bufferSizeSamples = {int(buffer_value)}\n\n'
            '[input]\n'
            f'device = {json.dumps(input_device, ensure_ascii=False)}\n'
            f'suggestedLatencySeconds = {latency}\n'
            'wasapiExclusiveMode = false\n\n'
            '[output]\n'
            f'device = {json.dumps(output_device, ensure_ascii=False)}\n'
            f'suggestedLatencySeconds = {latency}\n'
            'wasapiExclusiveMode = false\n'
        )
        backup_path = None
        temp_path = None
        try:
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            if CONFIG_PATH.exists():
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_path = CONFIG_PATH.with_name(f"FlexASIO.backup_{stamp}.toml")
                shutil.copy2(CONFIG_PATH, backup_path)

            # Validate the generated TOML before replacing the user's configuration.
            import tomllib
            parsed = tomllib.loads(content)
            if parsed.get("bufferSizeSamples") != int(buffer_value):
                raise ValueError("La validación del tamaño de buffer no coincide.")

            with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n",
                                             dir=str(CONFIG_PATH.parent), delete=False,
                                             suffix=".tmp", prefix="FlexASIO_") as temp_file:
                temp_file.write(content)
                temp_file.flush()
                temp_path = Path(temp_file.name)
            temp_path.replace(CONFIG_PATH)
            temp_path = None

            # Read back the actual file to confirm that Windows accepted the write.
            with CONFIG_PATH.open("rb") as config_file:
                saved = tomllib.load(config_file)
            if saved.get("bufferSizeSamples") != int(buffer_value):
                raise IOError("El archivo se guardó, pero la verificación posterior no coincide.")
            if saved.get("input", {}).get("device") != input_device:
                raise IOError("No se pudo verificar el dispositivo de entrada guardado.")
            if saved.get("output", {}).get("device") != output_device:
                raise IOError("No se pudo verificar el dispositivo de salida guardado.")

            self.status_var.set("Configuración guardada y verificada. Cerrá y volvé a abrir FL Studio para que FlexASIO la vuelva a leer.")
            self.dot.configure(text="● SAVED", fg=GREEN)
            backup_note = f"\n\nCopia de seguridad: {backup_path.name}" if backup_path else ""
            messagebox.showinfo(APP_NAME,
                                "Configuración guardada y verificada correctamente.\n\n"
                                "Cerrá y volvé a abrir FL Studio para que FlexASIO cargue los cambios.\n\n"
                                "Esto confirma el archivo de configuración, no la latencia real del motor." + backup_note)
        except Exception as exc:
            if temp_path is not None:
                try:
                    temp_path.unlink(missing_ok=True)
                except OSError:
                    pass
            self.dot.configure(text="● ERROR", fg="#F2B84B")
            self.status_var.set(f"No se pudo aplicar la configuración: {exc}")
            messagebox.showerror(APP_NAME, f"No se pudo guardar y verificar la configuración:\n\n{exc}")


if __name__ == "__main__":
    root = tk.Tk()
    VoltAudioApp(root)
    root.mainloop()
