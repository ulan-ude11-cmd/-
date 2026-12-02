from flask import Flask, request, jsonify
from flask_cors import CORS
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ============ НАСТРОЙКИ ПОЧТЫ ============
SMTP_SERVER = "smtp.yandex.ru"
SMTP_PORT = 587
EMAIL_FROM = "ваш_яндекс@yandex.ru"          # ← замените
EMAIL_PASSWORD = "пароль_приложения"         # ← пароль приложения Яндекса
EMAIL_TO = "o.mitrohina@atm.osphere.ru"
# ==========================================

@app.route("/send-report", methods=["POST"])
def send_report():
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

        # Прикрепляем все файлы
        for key in request.files:
            file = request.files[key]
            if file and file.filename:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(file.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename={file.filename}"
                )
                msg.attach(part)

        # Отправка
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

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
