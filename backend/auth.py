import time
import requests
from models import db, Employee

# ---------------- 企业微信信息 ----------------
CORP_ID = "ww98f6496ee9f59e5f"
CORP_SECRET = "UtLdHUVmPknjec1jjvxFdXsC6K8Fe8LIpJ3byOZpUYU"

# 缓存 access_token，避免频繁请求
_access_token_cache = {
    "token": None,
    "expires_at": 0
}

def get_access_token():
    """
    获取企业微信 access_token，自动缓存，避免频繁请求。
    access_token 有效期 7200 秒。
    """
    now = time.time()
    if _access_token_cache["token"] and _access_token_cache["expires_at"] > now + 60:
        return _access_token_cache["token"]

    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={CORP_ID}&corpsecret={CORP_SECRET}"
    res = requests.get(url).json()
    if res.get("errcode") != 0:
        raise Exception(f"get_access_token failed: {res}")
    _access_token_cache["token"] = res["access_token"]
    _access_token_cache["expires_at"] = now + res.get("expires_in", 7200)
    return _access_token_cache["token"]

def get_userid_from_code(code: str) -> str:
    """
    用企业微信 code 换取用户 UserId
    """
    token = get_access_token()
    url = f"https://qyapi.weixin.qq.com/cgi-bin/user/getuserinfo?access_token={token}&code={code}"
    res = requests.get(url).json()
    if res.get("errcode") != 0:
        raise Exception(f"get_userid_from_code failed: {res}")
    return res["UserId"]

def get_role_by_wecom_userid(user_id: str):
    """
    根据企业微信 UserId 查询数据库权限
    """
    if not user_id:
        return "anonymous", None
    emp = db.session.query(Employee).filter_by(wecom_user_id=user_id).first()
    if not emp:
        return "anonymous", None
    return ("admin" if emp.is_admin else "employee"), emp
