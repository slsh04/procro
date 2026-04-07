from flask import Flask, request, Response, render_template
import requests

app = Flask(__name__)

@app.route('/')
def index():
    """Главная страница с формой ввода URL."""
    return render_template('index.html')

@app.route('/proxy')
def proxy():
    """Прокси-эндпоинт: принимает параметр url и возвращает ответ от целевого сервера."""
    target_url = request.args.get('url')
    if not target_url:
        return "Missing 'url' parameter", 400

    # Добавляем схему http://, если её нет
    if not target_url.startswith(('http://', 'https://')):
        target_url = 'http://' + target_url

    try:
        # Выполняем запрос к целевому URL
        resp = requests.get(target_url, stream=True, timeout=10)

        # Заголовки, которые не нужно передавать клиенту (чтобы избежать проблем с кодированием)
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [
            (name, value) for name, value in resp.raw.headers.items()
            if name.lower() not in excluded_headers
        ]

        # Возвращаем ответ клиенту
        return Response(resp.content, status=resp.status_code, headers=headers)

    except requests.exceptions.RequestException as e:
        return f"Ошибка при запросе: {e}", 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', use_reloader=False)
