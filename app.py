import os
from flask import (
    Flask,
    request,
    redirect,
    url_for,
    render_template_string,
    send_from_directory,
    abort,
)

app = Flask(__name__)

BASE_DIR = os.path.abspath(r"C:\Users\Wassim\Documents\fichiers_nas")
os.makedirs(BASE_DIR, exist_ok=True)

HTML_PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Pont Fichiers Local</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0b1120; color: #e2e8f0; max-width: 720px; margin: 2rem auto; padding: 0 1rem; }
    .box { background: #131c31; padding: 1.25rem; border-radius: 12px; margin-bottom: 1rem; }
    button { background: #38bdf8; color: #0b1120; border: none; padding: 0.5rem 1rem; border-radius: 8px; font-weight: 700; cursor: pointer; }
    table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
    th, td { text-align: left; padding: 0.6rem; border-bottom: 1px solid rgba(148,163,184,0.15); }
    a { color: #38bdf8; }
  </style>
</head>
<body>
  <div class="box">
    <h2>Dossier : {{ base_dir }}</h2>
    <form action="/upload" method="post" enctype="multipart/form-data">
      <input type="file" name="file" required>
      <button type="submit">Envoyer</button>
    </form>
    <table>
      <thead><tr><th>Fichier</th><th>Taille (Ko)</th><th>Action</th></tr></thead>
      <tbody>
        {% for f in files %}
        <tr>
          <td>{{ f.name }}</td>
          <td>{{ f.size }}</td>
          <td><a href="/download/{{ f.name }}">Télécharger</a></td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
</body>
</html>"""


def safe_file_path(filename):
    name = os.path.basename(filename)
    full = os.path.realpath(os.path.join(BASE_DIR, name))
    base = os.path.realpath(BASE_DIR)
    if os.path.commonpath([base, full]) != base:
        return None
    return full


@app.route("/")
def index():
    files = []
    for item in sorted(os.listdir(BASE_DIR)):
        p = os.path.join(BASE_DIR, item)
        if os.path.isfile(p):
            files.append({"name": item, "size": round(os.path.getsize(p) / 1024, 1)})
    return render_template_string(HTML_PAGE, files=files, base_dir=BASE_DIR)


@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    if f and f.filename:
        target = safe_file_path(f.filename)
        if not target:
            abort(400)
        f.save(target)
    return redirect(url_for("index"))


@app.route("/download/<filename>")
def download(filename):
    target = safe_file_path(filename)
    if not target or not os.path.isfile(target):
        abort(404)
    return send_from_directory(BASE_DIR, os.path.basename(target), as_attachment=True)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
  
