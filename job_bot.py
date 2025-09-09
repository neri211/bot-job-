import requests # Solo necesitamos requests para una API
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import sqlite3

# --- 1. CONFIGURACIÓN ---
# ¡NUEVA URL! Esta es la URL de la API de Remotive para buscar trabajos de Python
API_URL = "https://remotive.com/api/remote-jobs?search=python"

# Configuración del correo electrónico (llena tus datos)
SENDER_EMAIL = "nerirubio638@gmail.com"
RECEIVER_EMAIL = "nerirubio638@gmail.com"
APP_PASSWORD = "jvvhxbqptzeqcpvh"  # Usa una contraseña de aplicación si usas Gmail

# --- 2. FUNCIÓN PARA ENVIAR EL CORREO (sin cambios) ---
# --- 2. FUNCIÓN PARA ENVIAR EL CORREO (con la corrección) ---
def send_email(jobs_list):
    message = MIMEMultipart("alternative")
    message["Subject"] = "🤖 ¡Nuevas Ofertas de Empleo para Python (vía API)!"
    message["From"] = SENDER_EMAIL
    message["To"] = RECEIVER_EMAIL

    html_body = "<html><body><h2>Estas son las ofertas de empleo encontradas hoy:</h2>"
    for job in jobs_list:
        html_body += f"""
        <div style="margin-bottom: 20px; border-bottom: 1px solid #eee; padding-bottom: 10px;">
          <h3 style="margin: 0;">{job['title']}</h3>
          <p style="margin: 5px 0;"><strong>Compañía:</strong> {job['company']}</p>
          <a href="{job['link']}" style="color: #007bff; text-decoration: none;">Ver oferta</a>
        </div>
        """
    html_body += "</body></html>"
    
    # --- LA CORRECCIÓN CLAVE ESTÁ EN ESTA LÍNEA ---
    message.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, message.as_string())
        server.quit()
        print("✅ ¡Correo enviado exitosamente!")
    except Exception as e:
        print(f"❌ Error al enviar el correo: {e}")
# --- 3. FUNCIÓN PRINCIPAL DE EJECUCIÓN (la más simple hasta ahora) ---
def run_bot():
    print("Buscando empleos a través de la API de Remotive...")
    
    # Hacemos la petición a la API
    response = requests.get(API_URL)
    # Los datos vienen en formato JSON, los convertimos a un diccionario de Python
    data = response.json()
    
    # Los trabajos están dentro de una llave llamada 'jobs'
    jobs = data.get('jobs', [])
    
    print(f"Se encontraron {len(jobs)} empleos en la API.")
    scraped_jobs = []

    for job in jobs:
        # Extraemos los datos directamente del diccionario
        scraped_jobs.append({
            "title": job['title'],
            "company": job['company_name'],
            "link": job['url']
        })

    if not scraped_jobs:
        print("No se encontraron trabajos en la API.")
        return

    # El código de la base de datos funciona igual
    conn = sqlite3.connect('jobs.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            link TEXT NOT NULL UNIQUE
        )
    ''')

    new_jobs_for_email = []
    for job in scraped_jobs:
        try:
            cursor.execute("INSERT INTO jobs (title, company, link) VALUES (?, ?, ?)",
                           (job['title'], job['company'], job['link']))
            conn.commit()
            new_jobs_for_email.append(job)
        except sqlite3.IntegrityError:
            pass
    
    conn.close()

    print(f"Se encontraron {len(new_jobs_for_email)} empleos NUEVOS.")

    if new_jobs_for_email:
        send_email(new_jobs_for_email)
    else:
        print("No hay ofertas nuevas para enviar. El proceso ha finalizado.")

# --- PUNTO DE ENTRADA DEL SCRIPT ---
if __name__ == "__main__":
    run_bot()