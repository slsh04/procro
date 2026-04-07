from flask import Flask, request, Response, render_template
import requests

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/proxy')
def proxy():
    target_url = request.args.get('url')
    if not target_url:
        return "Missing url parameter", 400
    
    # Optional: validate URL to avoid malicious usage
    # Добавим простую проверку
    if not target_url.startswith(('http://', 'https://')):
        target_url = 'http://' + target_url
    
    try:
        resp = requests.get(target_url, stream=True, timeout=10)
        # Исключаем некоторые заголовки, чтобы не возникало проблем
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(name, value) for name, value in resp.raw.headers.items() if name.lower() not in excluded_headers]
        
        return Response(resp.content, status=resp.status_code, headers=headers)
    except Exception as e:
        return f"Error fetching URL: {e}", 500

if __name__ == '__main__':
    app.run(debug=True)