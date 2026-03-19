import sys
import os
import time
import base64
import subprocess
import pyautogui
from io import BytesIO
from PIL import ImageGrab
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

# Configuración
MODELO_VISION = "llama3.2-vision"
llm = ChatOllama(model=MODELO_VISION, temperature=0.1)

def motor_de_accion(respuesta_ia):
    if "[RUN_APP:" in respuesta_ia:
        app = respuesta_ia.split("[RUN_APP:")[1].split("]")[0].strip().lower()
        rutas = {"excel": "excel", "powerpoint": "powerpnt", "word": "winword"}
        subprocess.Popen(f"start {rutas.get(app, app)}", shell=True)
        time.sleep(2)
    if "[WRITE:" in respuesta_ia:
        texto = respuesta_ia.split("[WRITE:")[1].split("]")[0].strip()
        pyautogui.write(texto, interval=0.05)
    if "[PRESS:" in respuesta_ia:
        pyautogui.press(respuesta_ia.split("[PRESS:")[1].split("]")[0].strip().lower())

if len(sys.argv) > 1:
    orden = " ".join(sys.argv[1:])
    screenshot = ImageGrab.grab()
    buffered = BytesIO()
    screenshot.save(buffered, format="JPEG", quality=80)
    img_b64 = base64.b64encode(buffered.getvalue()).decode('utf-8')

    msg = HumanMessage(content=[
        {"type": "text", "text": f"ORDEN: {orden}. Ejecuta de inmediato."},
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
    ])

    res = llm.invoke([SystemMessage(content="Eres un asistente táctico. Solo usa comandos [RUN_APP:], [WRITE:], [PRESS:]."), msg])
    print(res.content)
    motor_de_accion(str(res.content))
