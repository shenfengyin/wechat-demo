import pandas as pd
import tempfile
import os

def export_employees_to_excel(employees):
    """
    employees: iterable of model instances (或 dict)，返回临时文件路径
    """
    rows = []
    for e in employees:
        rows.append({
            "ID": e.id,
            "姓名": e.name,
            "学历": e.edu,
            "岗位": e.level,
            "职称": e.titles,
            "额外积分": e.extra_points,
            "总积分": getattr(e, "total_score", 0.0),
            "wecom_user_id": e.wecom_user_id,
            "is_admin": e.is_admin
        })
    df = pd.DataFrame(rows)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
    tmp.close()
    df.to_excel(tmp.name, index=False)
    return tmp.name
