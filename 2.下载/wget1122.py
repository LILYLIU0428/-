import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

# 下载列表文件
file_path = "/share/home/liugezi/download_list.txt"

# 下载保存的根目录
download_root = "/share/home/liugezi/sra_downloads"
os.makedirs(download_root, exist_ok=True)

def download_file(url, save_dir):
    """用 wget 下载单个文件"""

    # 自动把 ftp → https
    if url.startswith("ftp://ftp.ncbi.nlm.nih.gov/"):
        url = url.replace(
            "ftp://ftp.ncbi.nlm.nih.gov/",
            "https://ftp.ncbi.nlm.nih.gov/"
        )

    cmd = ["wget", "-c", "-P", save_dir, url]
    print(f"开始下载: {url}")
    subprocess.run(cmd)
    print(f"完成: {url}")

# 控制线程数
max_threads = 4
executor = ThreadPoolExecutor(max_threads)

# 读取并解析列表文件
with open(file_path, "r") as f:
    futures = []
    for line in f:
        line = line.strip()
        if not line:
            continue

        parts = line.split()

        # 必须至少 5 列：ID + 3 SRA + 1 GTF
        if len(parts) < 5:
            print(f"格式异常，跳过: {line}")
            continue

        taxid = parts[0]
        gtf_link = parts[4]

        # 创建对应物种文件夹
        species_dir = os.path.join(download_root, taxid)
        os.makedirs(species_dir, exist_ok=True)

        # 下载 GTF
        futures.append(
            executor.submit(download_file, gtf_link, species_dir)
        )

# 等待所有下载完成
for future in futures:
    future.result()

print("所有 GTF 下载完成！")
