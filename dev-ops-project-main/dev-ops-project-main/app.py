import os
import sqlite3
from contextlib import closing
from flask import (Flask, request, render_template, redirect, abort,
                   jsonify, flash, url_for)

from db import get_db, init_db
from services import (
    shorten_url, shorten_url_custom, resolve_url, list_urls, update_url,
    delete_url, get_stats, record_hit, is_valid_url, is_valid_code, clamp_paging,
)
from api import api

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")  # needed for flash()
app.register_blueprint(api)

INVALID_URL = "Invalid url, it should start with http:// or https://"
INVALID_CODE = "Invalid code: use letters/numbers only, max 32 chars, not a reserved word"


@app.route("/", methods=["GET", "POST"])
def index():
    mode = request.values.get("mode", "shorten")
    if mode not in ("shorten", "resolve"):
        mode = "shorten"

    if request.method == "GET":
        return render_template("index.html", mode=mode)

    value = request.form.get("url", "").strip()
    custom = request.form.get("code", "").strip()

    def render(status=200, **ctx):
        return render_template("index.html", mode=mode, value=value, custom=custom, **ctx), status

    if mode == "resolve":
        long_url = resolve_url(value)
        if long_url is None:
            return render(404, error="Short URL not found")
        return render(resolved_url=long_url)

    if not is_valid_url(value):
        return render(400, error=INVALID_URL)

    if custom:
        if not is_valid_code(custom):
            return render(400, error=INVALID_CODE)
        if not shorten_url_custom(value, custom):
            return render(409, error="Code already taken")
        code = custom
    else:
        code = shorten_url(value)

    return render(short_url=f"{request.url_root}{code}")


@app.get("/urls")
def list_urls_page():
    limit, offset = clamp_paging(
        request.args.get("limit", 20, type=int),
        request.args.get("offset", 0, type=int),
    )
    return render_template("urls.html", urls=list_urls(limit, offset),
                           stats=get_stats(), limit=limit, offset=offset)


@app.post("/urls/<code>/update")
def update_url_page(code):
    new_url = request.form.get("url", "").strip()
    if not is_valid_url(new_url):
        flash(INVALID_URL, "error")
    elif update_url(code, new_url):
        flash(f"Updated {code}", "success")
    else:
        flash("Short URL not found", "error")
    return redirect(url_for("list_urls_page"))


@app.post("/urls/<code>/delete")
def delete_url_page(code):
    if delete_url(code):
        flash(f"Deleted {code}", "success")
    else:
        flash("Short URL not found", "error")
    return redirect(url_for("list_urls_page"))


@app.route("/health")
def health():
    try:
        with closing(get_db()) as connection:
            connection.execute("SELECT COUNT(*) FROM urls")
        return jsonify(status="ok", database="ok"), 200
    except sqlite3.Error:
        return jsonify(status="error", database="unreachable"), 503


@app.route("/<short_url>")
def redirect_url(short_url):
    long_url = record_hit(short_url)
    if long_url is None:
        abort(404)
    return redirect(long_url)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0")
