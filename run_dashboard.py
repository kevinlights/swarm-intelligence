#!/usr/bin/env python3
# 启动可视化仪表盘的脚本

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# 导入并运行可视化模块
from visualization.dashboard import run_dashboard

if __name__ == "__main__":
    run_dashboard()