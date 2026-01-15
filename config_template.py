# -*- coding: utf-8 -*-
"""
FormingSuite 配置文件
修改此文件以适配你的工作环境和需求
"""

# ==================== 文件路径配置 ====================
# 工作目录
WORK_DIR = r'D:\work\雄伟\模具\报价系统\客户单件'

# 输入文件
INPUT_STP = r'5424843.stp'          # 原始 STP 文件
INPUT_IGS = r'5424843.igs'          # 转换后的 IGS 文件

# 输出文件
OUTPUT_BLANK_IGS = r'5424843_blank.igs'      # 料片 IGS 文件
OUTPUT_NESTING_DXF = r'5424843_nesting.dxf'  # 排样 DXF 文件

# 中间文件
TIPPING_DATA = r'tipping_data.json'  # UG 计算的冲压方向数据
FINAL_PROJECT = r'ready_for_blank.ftc'  # 成形求解后的项目

# ==================== 成形参数配置 ====================
# 成形类型: 'forming' 成形模 或 'draw' 拉延模
FORMING_TYPE = 'forming'

# 材料类型
MATERIAL_NAME = 'DC04'

# 网格参数
CHORD_DEVIATION = 0.1    # 弦偏差 (mm)
MAX_ELEM_SIZE = 10.0     # 最大单元尺寸 (mm)

# ==================== UG NX 配置 ====================
# UG 安装路径
UG_INSTALL_DIR = r'C:\Program Files\Siemens\NX 10.0'
UG_EXE = r'ugraf.exe'

# ==================== FormingSuite 配置 ====================
# FormingSuite 安装路径
FS_INSTALL_DIR = r'C:\Program Files\FTI\FormingSuite\2023.2.0'
FS_EXE = r'FS.exe'

# ==================== 搭边值计算 ====================
def calculate_overlap(thickness, forming_type):
    """
    计算搭边值
    forming: thickness * 3, 最小 8mm
    draw: 40mm
    """
    if forming_type.lower() == 'forming':
        value = thickness * 3
        value = max(value, 8.0)
    else:
        value = 40.0
    return value

# ==================== 使用说明 ====================
"""
1. 将此文件复制为 config_local.py
2. 修改上面的配置参数
3. 在脚本中导入使用:

    from config_local import *
"""
