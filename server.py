from flask import Flask, request, jsonify
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime

app = Flask(__name__)

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

@app.route("/send-report", methods=["POST", "OPTIONS"])
def send_report():
    if request.method == "OPTIONS":
        return jsonify({"status": "ok"}), 200
    # ... остальной код без изменений

# ============ НАСТРОЙКИ ПОЧТЫ ============
SMTP_SERVER = "smtp.mail.ru"
SMTP_PORT = 587
EMAIL_FROM = "mitrohina-olga@mail.ru"          # ← ваша почта Mail.ru
EMAIL_PASSWORD = "bruhova31116"       # ← пароль приложения Mail.ru
EMAIL_TO = "o.mitrohina@atm.osphere.ru"
# ==========================================

@app.route("/send-report", methods=["POST", "OPTIONS"])
def send_report():
    if request.method == "OPTIONS":
        return "", 200

    try:
        fio = request.form.get("fio", "")
        position = request.form.get("position", "")
        serial = request.form.get("serial", "")
        crimea = request.form.get("crimea", "")
        has_stand = request.form.get("has_stand", "")
        has_pack = request.form.get("has_pack", "")

        body = f"""Отчёт по установке УС

ФИО: {fio}
Должность: {position}
Серийный номер: {serial}
Крым: {crimea}
Подставка: {has_stand}
Упаковка: {has_pack}

Дата отправки: {datetime.now().strftime('%d.%m.%Y %H:%M')}
"""

        msg = MIMEMultipart()
        msg["From"] = EMAIL_FROM
        msg["To"] = EMAIL_TO
        msg["Subject"] = f"Отчёт УС {serial}"
        msg.attach(MIMEText(body, "plain", "utf-8"))

        for key in request.files:
            file = request.files[key]
            if file and file.filename:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(file.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", f"attachment; filename={file.filename}")
                msg.attach(part)

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_FROM, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()

        return jsonify({"status": "ok", "message": "Отчёт отправлен"})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/")
def index():
    return "Сервер отчётов работает"
