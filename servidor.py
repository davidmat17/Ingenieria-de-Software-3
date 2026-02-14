import socket
import threading
import sqlite3
from datetime import datetime
import os
from concurrent.futures import ThreadPoolExecutor  # 🔹 NUEVO

HOST = '0.0.0.0'
PORT = 5050
DB = "datos.db"
TXT_FILE = "datos.txt"

lock = threading.Lock()

# 🔹 Número máximo de hilos en el pool
MAX_WORKERS = 20   # puedes ajustarlo según pruebas con JMeter

# 🔹 Inicializar SQLite
def init_db():
    if not os.path.exists(DB):
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip TEXT,
            mensaje TEXT,
            ultima_letra TEXT,
            contador INTEGER,
            fecha TEXT
        )
        """)
        conn.commit()
        conn.close()

# 🔹 Función que maneja cada cliente (NO SE MODIFICA)
def handle_client(client_socket, addr):
    print(f"Conexión desde {addr}")
    try:
        data = client_socket.recv(1024).decode('utf-8').strip()
        if data:
            ultima_letra = data[-1]
            contador = data.count(ultima_letra)

            response = f"La letra '{ultima_letra}' se repite {contador} veces en '{data}'\n"
            client_socket.sendall(response.encode('utf-8'))

            with lock:
                conn = sqlite3.connect(DB)
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO registros (ip, mensaje, ultima_letra, contador, fecha) VALUES (?, ?, ?, ?, ?)",
                    (addr[0], data, ultima_letra, contador, datetime.now().isoformat())
                )
                conn.commit()
                conn.close()

                with open(TXT_FILE, "a", encoding="utf-8") as f:
                    f.write(f"{datetime.now()} | {addr[0]} | {data} | {ultima_letra} | {contador}\n")

    finally:
        client_socket.close()
        print(f"Conexión con {addr} cerrada")

# 🔹 Inicializar base de datos
init_db()

# 🔹 Crear socket TCP
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)
print(f"Servidor TCP escuchando en {HOST}:{PORT}...")

# 🔹 Crear Thread Pool
executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)

# 🔹 Loop principal
while True:
    client_socket, addr = server_socket.accept()
    executor.submit(handle_client, client_socket, addr)  # 🔹 AQUÍ ESTÁ EL CAMBIO
