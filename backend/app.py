from flask import Flask, request, jsonify, send_from_directory, send_file, abort
from flask_cors import CORS
import os

from models import db, Employee
from score import ScoreCalculator
from auth import get_user_id_from_request, get_role_by_userid
from utils import export_employees_to_excel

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

# ---------- 前端页面 ----------
@app.route("/")
def index():
    return send_from_directory("../frontend", "index.html")

# 让静态资源也能通过 Flask 提供（如 main.js / style.css）
@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory("../frontend", filename)

# ---------- API ----------
@app.route("/api/employee", methods=["POST"])
def add_employee():
    """
    添加员工
    body JSON:
    {
      "name": "...",
      "edu": "...",
      "level": "...",
      "titles": ["t1","t2"],
      "extra_points": 1.5,
      "wecom_user_id": "zhangsan",   # 可选
      "is_admin": false               # 可选
    }
    """
    data = request.json or {}
    titles = data.get("titles") or []
    emp = Employee(
        name=data.get("name") or "",
        edu=data.get("edu") or "other",
        level=data.get("level"),
        titles=",".join(titles),
        extra_points=float(data.get("extra_points") or 0.0),
        wecom_user_id=data.get("wecom_user_id"),
        is_admin=bool(data.get("is_admin", False))
    )
    # 计算积分并写入
    res = score_calc.calc(emp.edu, titles, emp.extra_points)
    emp.total_score = res["total_score"]

    db.session.add(emp)
    db.session.commit()
    return jsonify({"id": emp.id}), 201

@app.route("/api/employee/<int:emp_id>", methods=["PUT"])
def update_employee(emp_id):
    """
    更新员工（部分字段），并重新计算积分
    """
    emp = Employee.query.get(emp_id)
    if not emp:
        return jsonify({"error": "not found"}), 404
    data = request.json or {}
    if "name" in data:
        emp.name = data["name"]
    if "edu" in data:
        emp.edu = data["edu"]
    if "level" in data:
        emp.level = data["level"]
    if "titles" in data:
        titles = data.get("titles") or []
        emp.titles = ",".join(titles)
    if "extra_points" in data:
        emp.extra_points = float(data.get("extra_points") or 0.0)
    # 重新计算
    titles_list = emp.titles.split(",") if emp.titles else []
    res = score_calc.calc(emp.edu, titles_list, emp.extra_points)
    emp.total_score = res["total_score"]

    db.session.commit()
    return jsonify({"ok": True, "total_score": emp.total_score})

@app.route("/api/employee/me", methods=["GET"])
def get_my_employee():
    # 开发阶段：通过 query 参数或 header 取得 user_id
    user_id = get_user_id_from_request(request)
    if not user_id:
        return jsonify({"error": "missing user_id (dev use header x-user-id or ?user_id=... )"}), 400
    role, emp = get_role_by_userid(db.session, user_id)
    if role == "anonymous":
        return jsonify({"error": "user not found in employee table"}), 404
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

@app.route("/api/employee/list", methods=["GET"])
def list_employees():
    """
    管理员权限接口：返回所有员工
    需要传 user_id 来校验是否管理员
    """
    user_id = get_user_id_from_request(request)
    role, emp = get_role_by_userid(db.session, user_id)
    if role != "admin":
        return jsonify({"error": "forbidden"}), 403
    emps = Employee.query.order_by(Employee.id.asc()).all()
    results = []
    for e in emps:
        results.append({
            "id": e.id, "name": e.name, "edu": e.edu, "level": e.level,
            "titles": e.titles.split(",") if e.titles else [],
            "extra_points": e.extra_points, "total_score": e.total_score,
            "wecom_user_id": e.wecom_user_id, "is_admin": e.is_admin
        })
    return jsonify(results)

@app.route("/api/export", methods=["GET"])
def export_employees():
    """
    管理员导出 Excel
    需要 user_id 验证
    """
    user_id = get_user_id_from_request(request)
    role, emp = get_role_by_userid(db.session, user_id)
    if role != "admin":
        return jsonify({"error": "forbidden"}), 403
    emps = Employee.query.order_by(Employee.id.asc()).all()
    file_path = export_employees_to_excel(emps)
    try:
        return send_file(file_path, as_attachment=True, download_name="employees.xlsx")
    finally:
        # 可选：删除临时文件（send_file 之后有时还在读，慎用）
        pass

# 简单健康检查
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
