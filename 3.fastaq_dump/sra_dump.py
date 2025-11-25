import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys

# 设置主目录路径
MAIN_DIR = "/share/home/liugezi/sra_downloads"

def process_sra_file(sra_file_path, output_dir):
    """
    对单个SRA文件执行fastq-dump命令，并使用推荐参数。
    
    :param sra_file_path: SRA文件的完整路径
    :param output_dir: 输出目录（与SRA文件在同一文件夹）
    """
    sra_filename = os.path.basename(sra_file_path)
    print(f"开始处理: {sra_filename} ...")
    
    # 命令行参数列表
    cmd = [
        'fastq-dump',
        '--split-files',       # 【修改点1】用于双端测序，生成 *_1.fastq 和 *_2.fastq
        '--gzip',              # 【修改点2】输出文件直接进行 gzip 压缩，节省空间
        '--skip-technical',    # 推荐：跳过测序仪产生的技术性读段，只保留生物学序列
        '--outdir', output_dir,
        sra_file_path
    ]
    
    try:
        # 运行命令行，check=True 表示如果命令失败会抛出异常
        result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print(f"✅ 成功处理: {sra_filename}")
        # print(result.stderr) # fastq-dump 的进度信息通常在 stderr 中
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 处理 {sra_filename} 时出错 (CalledProcessError): {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ 处理 {sra_filename} 时发生未知错误: {str(e)}")
        return False

def process_species_folder(species_folder):
    """
    处理单个物种文件夹中的所有SRA文件。
    
    :param species_folder: 物种文件夹的完整路径
    """
    # 查找所有以 .sra 或 .sralite 结尾的文件
    # 注意：如果你的文件后缀是 .sralite.1，请将下面修改为 f.endswith(('.sra', '.sralite.1'))
    sra_files = [f for f in os.listdir(species_folder) if f.endswith(('.sra', '.sralite'))]
    
    if not sra_files:
        print(f"警告: {os.path.basename(species_folder)} 中没有找到SRA文件。")
        return

    # 设置最大线程数为 3，因为每个物种只有 3 个文件。
    # 也可以根据服务器核心数设置更大的值，但这里暂定 3。
    with ThreadPoolExecutor(max_workers=3) as executor:
        print(f"--- 🚀 开始并行处理物种: {os.path.basename(species_folder)} ---")
        futures = []
        for sra_file in sra_files:
            sra_file_path = os.path.join(species_folder, sra_file)
            # 提交任务到线程池
            future = executor.submit(process_sra_file, sra_file_path, species_folder)
            futures.append(future)
            
        # 等待所有任务完成
        for future in as_completed(futures):
            # 获取任务结果，这里我们只打印日志，结果本身不重要
            future.result()
        print(f"--- ✅ 完成处理物种: {os.path.basename(species_folder)} ---")

def main(main_dir):
    """
    主函数：遍历主目录下的所有物种文件夹并处理。
    """
    if not os.path.exists(main_dir):
        print(f"❌ 错误: 主目录 {main_dir} 不存在。")
        return
    
    # 找到所有子文件夹
    species_folders = [os.path.join(main_dir, d) for d in os.listdir(main_dir) 
                      if os.path.isdir(os.path.join(main_dir, d))]
    
    if not species_folders:
        print(f"警告: 主目录 {main_dir} 中没有找到物种文件夹。")
        return
    
    # 逐个处理每个物种文件夹
    for folder in species_folders:
        process_species_folder(folder)

if __name__ == "__main__":
    # 使用硬编码的 MAIN_DIR，因为 SLURM 提交时可能不方便传递参数
    main(MAIN_DIR)