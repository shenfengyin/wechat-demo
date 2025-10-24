import os


def create_project_structure():
    base_dir = r"E:\MyProject\test"

    # 定义要创建的目录结构
    structure = {
        "backend": [
            "app.py",
            "models.py",
            "db.sqlite",
            "requirements.txt"
        ],
        "frontend": [
            "index.html",
            "main.js",
            "style.css"
        ],
        "": ["README.md"]  # 根目录下的文件
    }

    # 创建目录和文件
    for folder, files in structure.items():
        if folder:  # 如果有子文件夹
            folder_path = os.path.join(base_dir, folder)
            os.makedirs(folder_path, exist_ok=True)
            print(f"创建文件夹: {folder_path}")

        for file in files:
            if folder:
                file_path = os.path.join(base_dir, folder, file)
            else:
                file_path = os.path.join(base_dir, file)

            # 如果文件已存在，跳过创建
            if os.path.exists(file_path):
                print(f"文件已存在，跳过: {file_path}")
                continue

            # 创建空文件
            with open(file_path, 'w', encoding='utf-8') as f:
                pass
            print(f"创建文件: {file_path}")


if __name__ == "__main__":
    create_project_structure()
    print("项目结构创建完成！")
    print("注意：由于文件夹正在使用，无法重命名 'test' 为 'wechat_h5_demo'")
    print("您可以在关闭所有使用此文件夹的程序后手动重命名")