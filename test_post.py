import requests

url = "http://127.0.0.1:5000/api/employee"
data = {
    "name": "李四",
    "edu": "master",
    "level": "staff",
    "titles": ["engineer"],
    "extra_points": 1.0,
    "wecom_user_id": "hr1",
    "is_admin": True
}

resp = requests.post(url, json=data)
print(resp.status_code)
print(resp.text)
