import os
import subprocess

# 下载列表文件
file_path = "/share/home/liugezi/download_list1.txt"

# 下载保存的根目录
download_root = "/share/home/liugezi/sra_downloads"

# 如果目录不存在，就创建
if not os.path.exists(download_root):
    os.makedirs(download_root)

# 读取文件
with open(file_path, "r") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue  # 跳过空行
        parts = line.split()  # 默认按空格或制表符分割
        if len(parts) < 5:
            print(f"行格式不对，跳过: {line}")
            continue

        taxid = parts[0]
        sra_links = parts[1:4]
        gtf_link = parts[4]

        # 为每个物种创建目录
        species_dir = os.path.join(download_root, taxid)
        os.makedirs(species_dir, exist_ok=True)

        # 下载 SRA 数据
        for sra_url in sra_links:
            cmd = ["wget", "-c", "-P", species_dir, sra_url]  # -c 表示断点续传
            print(f"正在下载 {sra_url} ...")
            subprocess.run(cmd)

        # 下载 GTF 文件
        cmd = ["wget", "-c", "-P", species_dir, gtf_link]
        print(f"正在下载 {gtf_link} ...")
        subprocess.run(cmd)

print("所有下载完成！")
