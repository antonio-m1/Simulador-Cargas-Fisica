import gradio as gr
import math
import matplotlib.pyplot as plt
import numpy as np

k = 8.99e9

# --- FUNCIONES MATEMÁTICAS ---
def calcular_fuerza_2d(q_fuente, x_fuente, y_fuente, q_objetivo, x_objetivo, y_objetivo):
    dx = x_objetivo - x_fuente
    dy = y_objetivo - y_fuente
    r2 = dx**2 + dy**2
    if r2 == 0:
        return 0, 0 
    r = math.sqrt(r2)
    factor = (k * q_fuente * q_objetivo) / (r**3)
    return factor * dx, factor * dy

def calcular_campo_2d(q_fuente, x_fuente, y_fuente, x_punto, y_punto):
    dx = x_punto - x_fuente
    dy = y_punto - y_fuente
    r2 = dx**2 + dy**2
    if r2 == 0:
        return 0, 0 
    r = math.sqrt(r2)
    factor = (k * q_fuente) / (r**3) 
    return factor * dx, factor * dy

# --- FUNCIÓN PRINCIPAL PARA LA INTERFAZ ---
def simular(modo, q1, x1, y1, q2, x2, y2, q3, x3, y3, objetivo, xp, yp):
    cargas = [
        {"q": q1, "x": x1, "y": y1},
        {"q": q2, "x": x2, "y": y2},
        {"q": q3, "x": x3, "y": y3}
    ]
    
    fig, ax = plt.subplots(figsize=(6, 6))
    
    if modo == "Fuerza Neta (3 cargas)":
        obj_idx = int(objetivo) - 1
        Fx_total = 0
        Fy_total = 0
        q_obj = cargas[obj_idx]["q"]
        x_obj = cargas[obj_idx]["x"]
        y_obj = cargas[obj_idx]["y"]

        for i in range(3):
            if i != obj_idx: 
                Fx, Fy = calcular_fuerza_2d(cargas[i]["q"], cargas[i]["x"], cargas[i]["y"], q_obj, x_obj, y_obj)
                Fx_total += Fx
                Fy_total += Fy

        magnitud = math.sqrt(Fx_total**2 + Fy_total**2)
        angulo = math.degrees(math.atan2(Fy_total, Fx_total))

        # Dibujar
        for i, c in enumerate(cargas):
            color, signo = ('red', '+') if c["q"] > 0 else ('blue', '-')
            ax.scatter(c["x"], c["y"], color=color, s=200, zorder=5)
            ax.text(c["x"] + 0.02, c["y"] + 0.02, f'q{i+1} ({signo})', fontsize=12, fontweight='bold')
        
        escala = 0.15 / max(abs(Fx_total), abs(Fy_total), 1e-10) 
        ax.arrow(x_obj, y_obj, Fx_total * escala, Fy_total * escala, 
                 head_width=0.04, head_length=0.04, fc='green', ec='green', linewidth=3, zorder=6)
        ax.set_title(f'Fuerza Neta sobre Carga {obj_idx + 1}')
        
        resultado_texto = f"Fuerza Neta: ({Fx_total:.4f}, {Fy_total:.4f}) N\nMagnitud: {magnitud:.4f} N\nDirección: {angulo:.2f}°"

    else: # Campo Eléctrico
        Ex_total = 0
        Ey_total = 0
        for i in range(3):
            Ex, Ey = calcular_campo_2d(cargas[i]["q"], cargas[i]["x"], cargas[i]["y"], xp, yp)
            Ex_total += Ex
            Ey_total += Ey
        
        magnitud = math.sqrt(Ex_total**2 + Ey_total**2)
        angulo = math.degrees(math.atan2(Ey_total, Ex_total))

        # Cuadrícula para líneas de campo
        x_vals = np.linspace(min([c["x"] for c in cargas] + [xp]) - 0.2, max([c["x"] for c in cargas] + [xp]) + 0.2, 20)
        y_vals = np.linspace(min([c["y"] for c in cargas] + [yp]) - 0.2, max([c["y"] for c in cargas] + [yp]) + 0.2, 20)
        X, Y = np.meshgrid(x_vals, y_vals)
        
        Ex_grid = np.zeros_like(X)
        Ey_grid = np.zeros_like(Y)
        for c in cargas:
            if c["q"] == 0: continue
            dx = X - c["x"]
            dy = Y - c["y"]
            r2 = dx**2 + dy**2
            r2[r2 == 0] = 1e-12
            r = np.sqrt(r2)
            factor = (k * c["q"]) / (r**3)
            Ex_grid += factor * dx
            Ey_grid += factor * dy
            
        ax.streamplot(X, Y, Ex_grid, Ey_grid, color='purple', density=1.2, linewidth=1, arrowstyle='->')
        
        for i, c in enumerate(cargas):
            color, signo = ('red', '+') if c["q"] > 0 else ('blue', '-')
            ax.scatter(c["x"], c["y"], color=color, s=300, zorder=5)
            ax.text(c["x"] + 0.03, c["y"] + 0.03, f'q{i+1} ({signo})', fontsize=12, fontweight='bold')
            
        ax.scatter(xp, yp, color='black', marker='X', s=150, zorder=5)
        ax.text(xp + 0.03, yp + 0.03, 'Punto P', fontsize=12, fontweight='bold')
        ax.set_title('Líneas de Campo Eléctrico')
        
        resultado_texto = f"Campo en P: ({Ex_total:.2f}, {Ey_total:.2f}) N/C\nMagnitud: {magnitud:.2f} N/C\nDirección: {angulo:.2f}°"

    ax.set_xlabel('Posición X (m)')
    ax.set_ylabel('Posición Y (m)')
    ax.grid(True, linestyle='--', alpha=0.6)
    
    return fig, resultado_texto

# --- CONSTRUCCIÓN DE LA INTERFAZ GRÁFICA ---
with gr.Blocks(title="Simulador de Cargas") as demo:
    gr.Markdown("# ⚡ Simulador de Fuerzas y Campo Eléctrico")
    gr.Markdown("Ingresa los datos de las 3 cargas y elige el cálculo a realizar.")
    
    with gr.Row():
        with gr.Column():
            modo = gr.Radio(["Fuerza Neta (3 cargas)", "Campo Eléctrico en un Punto"], label="Modo de cálculo", value="Fuerza Neta (3 cargas)")
            
            with gr.Accordion("Carga 1", open=True):
                q1 = gr.Number(label="Carga q1 (C)", value=2e-6)
                x1 = gr.Number(label="Posición X1 (m)", value=0.0)
                y1 = gr.Number(label="Posición Y1 (m)", value=0.0)
            with gr.Accordion("Carga 2", open=True):
                q2 = gr.Number(label="Carga q2 (C)", value=-3e-6)
                x2 = gr.Number(label="Posición X2 (m)", value=0.40)
                y2 = gr.Number(label="Posición Y2 (m)", value=0.0)
            with gr.Accordion("Carga 3", open=True):
                q3 = gr.Number(label="Carga q3 (C)", value=4e-6)
                x3 = gr.Number(label="Posición X3 (m)", value=0.0)
                y3 = gr.Number(label="Posición Y3 (m)", value=0.30)
            
            objetivo = gr.Dropdown([1, 2, 3], label="Carga objetivo (para fuerza)", value=1)
            xp = gr.Number(label="Punto P - X (m)", value=0.20)
            yp = gr.Number(label="Punto P - Y (m)", value=0.20)
            
            btn = gr.Button("Calcular", variant="primary")
        
        with gr.Column():
            plot = gr.Plot(label="Visualización")
            resultado = gr.Textbox(label="Resultados", lines=4)
    
    btn.click(fn=simular, 
              inputs=[modo, q1, x1, y1, q2, x2, y2, q3, x3, y3, objetivo, xp, yp], 
              outputs=[plot, resultado])

demo.launch()