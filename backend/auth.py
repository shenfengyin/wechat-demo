# 开发阶段的简易权限模块
# 真实环境建议用企业微信 OAuth 验证并在后端校验

from models import Employee

def get_user_id_from_request(req):
    """
    开发阶段：优先从请求头 x-user-id，再从 query 参数 user_id 获取。
    在企业微信集成时，应从 OAuth 回调获得 userId 并传入后端。
    """
    uid = req.headers.get("x-user-id")
    if uid:
        return uid
    uid = req.args.get("user_id")
    return uid

def get_role_by_userid(db_session, user_id):
    """
    根据 wecom_user_id 到数据库查用户，并读取 is_admin 字段。
    若找不到用户，返回 'anonymous'。
    """
    if not user_id:
        return "anonymous", None
    emp = db_session.query(Employee).filter_by(wecom_user_id=user_id).first()
    if not emp:
        return "anonymous", None
    return ("admin" if emp.is_admin else "employee"), emp
