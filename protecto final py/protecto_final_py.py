import serial
import tkinter as tk
from tkinter import Canvas
import math
import mysql.connector
from datetime import datetime


arduino = serial.Serial('COM4', 9600)


conexion = mysql.connector.connect(
    host="localhost",
    user="root",
    password="domicilio2104",
    database="radar"
)

cursor = conexion.cursor()


ventana = tk.Tk()
ventana.title("RADAR ULTRASONICO")
ventana.geometry("800x600")
ventana.configure(bg="black")

canvas = Canvas(
    ventana,
    width=800,
    height=600,
    bg="black"
)

canvas.pack()

# CENTRO
cx = 400
cy = 550

# ARCOS
for r in range(100, 500, 100):

    canvas.create_arc(
        cx-r,
        cy-r,
        cx+r,
        cy+r,
        start=0,
        extent=180,
        outline="green",
        style="arc",
        width=2
    )

# LINEAS
for angulo in range(0, 181, 30):

    x = cx + 500 * math.cos(math.radians(angulo))
    y = cy - 500 * math.sin(math.radians(angulo))

    canvas.create_line(
        cx,
        cy,
        x,
        y,
        fill="green"
    )

texto = canvas.create_text(
    150,
    30,
    fill="lime",
    font=("Arial", 15),
    text="RADAR"
)

linea = None
punto = None

def actualizar():

    global linea
    global punto

    try:

        dato = arduino.readline().decode().strip()

        if "," in dato:

            angulo, distancia = dato.split(",")

            angulo = int(angulo)
            distancia = int(distancia)

            
            fecha = datetime.now()

            sql = """
            INSERT INTO datos_radar
            (fecha, angulo, distancia)
            VALUES(%s,%s,%s)
            """

            valores = (
                fecha,
                angulo,
                distancia
            )

            cursor.execute(sql, valores)
            conexion.commit()

          
            if linea:
                canvas.delete(linea)

            if punto:
                canvas.delete(punto)

            # LINEA
            x = cx + 500 * math.cos(
                math.radians(angulo)
            )

            y = cy - 500 * math.sin(
                math.radians(angulo)
            )

            linea = canvas.create_line(
                cx,
                cy,
                x,
                y,
                fill="lime",
                width=3
            )

            # OBJETO
            if distancia < 100:

                px = cx + distancia * 5 * math.cos(
                    math.radians(angulo)
                )

                py = cy - distancia * 5 * math.sin(
                    math.radians(angulo)
                )

                punto = canvas.create_oval(
                    px-6,
                    py-6,
                    px+6,
                    py+6,
                    fill="red"
                )

            canvas.itemconfig(
                texto,
                text=f"Angulo: {angulo}  Distancia: {distancia} cm"
            )

    except:
        pass

    ventana.after(20, actualizar)

actualizar()

ventana.mainloop()
