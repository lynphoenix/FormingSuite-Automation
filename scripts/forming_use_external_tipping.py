# -*- coding: utf-8 -*-
"""
从外部文件读取冲压方向数据
"""

import json
import os

IGS_FILE = r'D:\work\雄伟\模具\报价系统\客户单件\5424843.igs'
TIPPING_DATA_FILE = r'D:\work\雄伟\模具\报价系统\客户单件\tipping_data.json'

def log_msg(msg, level="INFO"):
    print(f"[{level}] {msg}")

def read_tipping_from_file():
    """从外部文件读取冲压方向"""
    if not os.path.exists(TIPPING_DATA_FILE):
        log_msg(f"冲压方向数据文件不存在: {TIPPING_DATA_FILE}", "ERROR")
        return None

    try:
        with open(TIPPING_DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)

        tipping = data.get('tipping_direction', {})
        x = tipping.get('x', 0.0)
        y = tipping.get('y', 0.0)
        z = tipping.get('z', 1.0)

        log_msg(f"从文件读取冲压方向: ({x}, {y}, {z})")
        return (x, y, z)

    except Exception as e:
        log_msg(f"读取冲压方向数据失败: {e}", "ERROR")
        return None

def test_external_tipping():
    print("=" * 70)
    print("测试从外部文件读取冲压方向")
    print("=" * 70)

    # 新建项目并导入零件
    new_project()
    geometry.import_part(IGS_FILE)
    part = get_feature_by_tag('ftiTagSkin', -1)
    log_msg(f"零件导入成功: {part.name}")

    # 定义材料
    geom = part.geometry
    thickness = geom.thickness if hasattr(geom, 'thickness') else 2.5
    geometry.define_material(part, 'DC04', thickness)
    geometry.define_skin_location(part, 'middle')
    log_msg(f"材料定义完成，料厚: {thickness} mm")

    # 生成网格
    create_workbench_by_type('Process')
    process.generate_mesh(0.1, 10.0)
    log_msg("网格生成完成")

    # 从文件读取冲压方向
    print("\n" + "=" * 70)
    print("读取外部冲压方向数据")
    print("=" * 70)

    tipping_vector = read_tipping_from_file()

    if tipping_vector is None:
        log_msg("使用默认冲压方向 (0, 0, 1)", "WARN")
        tipping_vector = (0.0, 0.0, 1.0)

    log_msg(f"使用冲压方向: {tipping_vector}")

    # 创建冲压方向
    geometry.create_tipping(part, tipping_vector)
    log_msg("冲压方向已创建")

    # 创建压料面
    tipping_attr = part.get_attribute_by_tag('ftiTagTipping', -1)
    if tipping_attr is not None:
        geometry.create_flat_binder(part, tipping_attr, 0.0)
        log_msg("压料面已创建")

    # 保存项目
    save_file = r'D:\work\雄伟\模具\报价系统\客户单件\5424843_external_tipping.ftc'
    save_project(save_file)
    log_msg(f"项目已保存: {save_file}")

    print("\n" + "=" * 70)
    print("完成！请在 FormingSuite 中查看结果")
    print("=" * 70)

if __name__ == '__main__':
    test_external_tipping()
