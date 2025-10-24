from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Employee(db.Model):
    __tablename__ = "employees"
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(80), nullable=False)
    edu = db.Column(db.String(50), default="other")
    level = db.Column(db.String(50))
    titles = db.Column(db.String(200))  # 逗号分隔
    extra_points = db.Column(db.Float, default=0.0)
    total_score = db.Column(db.Float, default=0.0)
    wecom_user_id = db.Column(db.String(100), unique=True, nullable=True)
    is_admin = db.Column(db.Boolean, default=False)
