from flask import Flask, request, jsonify, send_from_directory, abort
from flask_cors import CORS
import os, time
import requests
from models import db, Employee
from score import ScoreCalculator

app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, "db.sqlite")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + db_path
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)
with app.app_context():
    db.create_all()

score_calc = ScoreCalculator()

# 企业微信应用信息
CORP_ID = "ww98f6496ee9f59e5f"
CORP_SECRET = "UtLdHUVmPknjec1jjvxFdXsC6K8Fe8LIpJ3byOZpUYU"

# ---------------- access_token 缓存 ----------------
_token_cache = {"access_token": None, "expires_at": 0}


def get_access_token():
    now = time.time()
    if _token_cache["access_token"] and now < _token_cache["expires_at"]:
        return _token_cache["access_token"]

    token_url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    res = requests.get(token_url).json()
    if res.get("errcode") != 0:
        raise Exception(f"获取 access_token 失败: {res}")

    _token_cache["access_token"] = res["access_token"]
    _token_cache["expires_at"] = now + res.get("expires_in", 7200) - 60  # 提前60秒刷新
    return _token_cache["access_token"]


# ---------------- 前端主页 ----------------
@app.route("/")
def index():
    # return send_from_directory("../frontend", "index.html")
    return "server ok"  # 只为域名验证临时使用

# ---------------- 鉴权接口 ----------------
@app.route("/api/employee/me", methods=["GET"])
def get_my_employee():
    # 强制企业微信内置浏览器访问
    ua = request.headers.get("User-Agent", "").lower()
    if "wxwork" not in ua:
        abort(403, description="请使用企业微信内置浏览器访问")

    # 获取前端传来的 code
    code = request.args.get("code")
    if not code:
        return jsonify({"error": "missing code"}), 400

    try:
        access_token = get_access_token()
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    # 用 code 换取 UserId
    userid_url = f"https://qyapi.weixin.qq.com/cgi-bin/user/getuserinfo?access_token={access_token}&code={code}"
    res = requests.get(userid_url).json()
    if res.get("errcode") != 0:
        return jsonify({"error": "获取 UserId 失败", "detail": res}), 500

    user_id = res.get("UserId")
    emp = db.session.query(Employee).filter_by(wecom_user_id=user_id).first()
    if not emp:
        return jsonify({"error": "user not found"}), 404

    return jsonify({
        "id": emp.id,
        "name": emp.name,
        "edu": emp.edu,
        "level": emp.level,
        "titles": emp.titles.split(",") if emp.titles else [],
        "extra_points": emp.extra_points,
        "total_score": emp.total_score,
        "is_admin": emp.is_admin
    })


# ---------------- 静态资源 ----------------
@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory("../frontend", filename)


# ---------------- 健康检查 ----------------
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

@app.route("/WW_verify_pNDfDNuHcHn8CZ1J.txt")
def verify_file():
    return send_from_directory(".", "WW_verify_pNDfDNuHcHn8CZ1J.txt")  # "." 表示当前文件夹


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
