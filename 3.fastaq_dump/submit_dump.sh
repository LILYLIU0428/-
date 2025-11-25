#!/bin/bash
#SBATCH --job-name=FastQ_Dump        # 任务名称
#SBATCH --partition=mem512           # 【已修改：使用 mem512 通用队列】
#SBATCH --nodes=1                    # 申请 1 个节点
#SBATCH --ntasks=1                   # 主任务数
#SBATCH --cpus-per-task=6            # 申请 6 个CPU核心 (用于支持 Python 脚本中的多线程)
#SBATCH --mem=10G                    # 申请 10GB 内存
#SBATCH --time=12:00:00              # 最大运行时间为 12 小时
#SBATCH --output=dump_%j.out         # 标准输出文件
#SBATCH --error=dump_%j.err          # 错误输出文件

# --- 1. 加载 Conda 环境 ---
source /share/home/liugezi/miniconda3/etc/profile.d/conda.sh
conda activate fastaqdump

# --- 2. 运行 Python 脚本 ---
echo "开始运行 fastq-dump 批处理脚本..."
python /share/home/liugezi/sra_dump.py 

echo "所有 fastq-dump 任务已提交完成。"