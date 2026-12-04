from flask import Blueprint, request, jsonify

from services import (
    shorten_url, shorten_url_custom, resolve_url, get_url, list_urls,
    update_url, delete_url, get_stats, is_valid_url, is_valid_code,
)

api = Blueprint("api", __name__, url_prefix="/api")

INVALID_URL = "Invalid url, it should start with http:// or https://"


def _body_url(data):
    return str(data.get("url", "")).strip()


@api.post("/shorten")
def create_short_url():
    data = request.get_json(silent=True) or {}
    url = _body_url(data)
    custom = str(data.get("code", "")).strip()

    if not is_valid_url(url):
        return jsonify(error=INVALID_URL), 400

    if custom:
        if not is_valid_code(custom):
            return jsonify(error="Invalid code: use letters/numbers only, max 32 chars, not a reserved word"), 400
        if not shorten_url_custom(url, custom):
            return jsonify(error="Code already taken"), 409
        code = custom
    else:
        code = shorten_url(url)

    return jsonify(code=code, short_url=f"{request.url_root}{code}", long_url=url), 201


@api.post("/resolve")
def resolve():
    data = request.get_json(silent=True) or {}
    long_url = resolve_url(_body_url(data))
    if long_url is None:
        return jsonify(error="Short URL not found"), 404
    return jsonify(long_url=long_url)


@api.get("/urls")
def list_all():
    limit = request.args.get("limit", 20, type=int)
    offset = request.args.get("offset", 0, type=int)
    return jsonify([
        {"code": r["short_url"], "long_url": r["long_url"], "hits": r["hits"]}
        for r in list_urls(limit, offset)
    ])


@api.get("/urls/<code>")
def url_stats(code):
    row = get_url(code)
    if row is None:
        return jsonify(error="Short URL not found"), 404
    return jsonify(code=row["short_url"], long_url=row["long_url"], hits=row["hits"])


@api.put("/urls/<code>")
def update(code):
    data = request.get_json(silent=True) or {}
    url = _body_url(data)
    if not is_valid_url(url):
        return jsonify(error=INVALID_URL), 400
    if not update_url(code, url):
        return jsonify(error="Short URL not found"), 404
    return jsonify(code=code, long_url=url)


@api.delete("/urls/<code>")
def delete(code):
    if not delete_url(code):
        return jsonify(error="Short URL not found"), 404
    return "", 204


@api.get("/stats")
def stats():
    return jsonify(get_stats())
