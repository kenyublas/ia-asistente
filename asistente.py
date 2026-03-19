import os
import asyncio
import edge_tts
import pygame
import pygetwindow as gw
import speech_recognition as sr
import webbrowser
import subprocess
import pyautogui
import time
import base64
from io import BytesIO
from PIL import ImageGrab
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, BaseMessage

# --- CONFIGURACIÓN DE IDENTIDAD ---
VOZ_COLOMBIA = "es-CO-SalomeNeural"
USUARIO = "Jarvis" 
MODELO_VISION = "llama3.2-vision" 
historial_chat: list[BaseMessage] = []

# --- MOTOR DE ACCIÓN (EJECUCIÓN SIN RODEOS) ---
def motor_de_accion(respuesta_ia: str):
    try:
        if "[RUN_APP:" in respuesta_ia:
            app = respuesta_ia.split("[RUN_APP:")[1].split("]")[0].strip().lower()
            rutas = {
                "spotify": "spotify:", "whatsapp": "whatsapp:", 
                "excel": "excel", "powerpoint": "powerpnt", "word": "winword"
            }
            comando = rutas.get(app, app)
            subprocess.Popen(f"start {comando}", shell=True)
            time.sleep(2)

        if "[WRITE:" in respuesta_ia:
            texto = respuesta_ia.split("[WRITE:")[1].split("]")[0].strip()
            pyautogui.write(texto, interval=0.05)

        if "[PRESS:" in respuesta_ia:
            tecla = respuesta_ia.split("[PRESS:")[1].split("]")[0].strip().lower()
            pyautogui.press(tecla)

        if "[OPEN_URL:" in respuesta_ia:
            url = respuesta_ia.split("[OPEN_URL:")[1].split("]")[0].strip()
            webbrowser.open(url)

    except Exception as e:
        print(f"⚠️ Error en motor: {e}")

# --- VISIÓN ARTIFICIAL ---
def capturar_pantalla_base64():
    try:
        screenshot = ImageGrab.grab()
        screenshot.thumbnail((1280, 720)) 
        buffered = BytesIO()
        screenshot.save(buffered, format="JPEG", quality=80)
        return base64.b64encode(buffered.getvalue()).decode('utf-8')
    except Exception as e:
        print(f"⚠️ Error de visión: {e}")
        return None

# --- AUDIO Y VOZ ---
async def generar_voz(texto: str):
    # Limpieza final: eliminamos cualquier mención de nombre de la IA
    texto_limpio = texto.split("[")[0].replace("*", "").replace("F.R.I.D.A.Y.", "").replace("Friday", "").strip()
    if not texto_limpio: return
    
    archivo_mp3 = "res.mp3"
    communicate = edge_tts.Communicate(texto_limpio, VOZ_COLOMBIA)
    await communicate.save(archivo_mp3)
    
    pygame.mixer.init()
    pygame.mixer.music.load(archivo_mp3)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy(): await asyncio.sleep(0.1)
    pygame.mixer.quit()
    if os.path.exists(archivo_mp3): os.remove(archivo_mp3)

def hablar(texto: str):
    print(f"SISTEMA: {texto}")
    asyncio.run(generar_voz(texto))

def escuchar():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        print(f"\n👂 Escuchando a {USUARIO}...")
        try:
            audio = r.listen(source, timeout=None, phrase_time_limit=7)
            return r.recognize_google(audio, language='es-ES') # type: ignore
        except: return None

# --- CEREBRO TÁCTICO ---
llm = ChatOllama(model=MODELO_VISION, temperature=0.1)

SYSTEM_PROMPT = (
    f"Eres un asistente de control táctico para {USUARIO}. "
    "PROHIBIDO: Decir tu nombre, saludar, despedirte o usar negritas. "
    "MISION: Ejecutar comandos y describir brevemente la pantalla si se solicita. "
    "Solo responde con la acción realizada en una frase de menos de 10 palabras.\n\n"
    "COMANDOS: [RUN_APP: app], [WRITE: texto], [PRESS: tecla], [OPEN_URL: url]."
)

# --- BUCLE PRINCIPAL ---
os.system('cls' if os.name == 'nt' else 'clear')
print(f"🦾 SISTEMA AGENTE ACTIVO | USUARIO: {USUARIO}")
hablar(f"Protocolos iniciados, {USUARIO}. ¿Cuál es la primera orden?")

while True:
    comando = escuchar()
    if comando:
        print(f"🎙️ {USUARIO}: {comando}")
        if "salir" in comando.lower(): break
        
        img_b64 = capturar_pantalla_base64()
        
        msg = HumanMessage(
            content=[
                {"type": "text", "text": f"ORDEN: {comando}. Actúa de inmediato sin saludar ni decir tu nombre."},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
            ]
        )

        try:
            res = llm.invoke([SystemMessage(content=SYSTEM_PROMPT), msg]) 
            contenido = str(res.content)
            
            # Limpieza profunda de texto basura
            basura = ["¡Hola!", "Blas", "F.R.I.D.A.Y.", "Friday", "Jarvis", "Respuesta:", "Pantalla:", "**", "¡Eureka!"]
            for p in basura: contenido = contenido.replace(p, "")
            
            contenido = contenido.strip()
            if not contenido and "[" in str(res.content): 
                contenido = "Ejecutando comando."

            motor_de_accion(str(res.content))
            hablar(contenido)

        except Exception as e:
            print(f"⚠️ Error: {e}")