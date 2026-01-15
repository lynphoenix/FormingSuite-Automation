# -*- coding: utf-8 -*-
import os
import math
import json

IGS_FILE = r'D:\work\雄伟\模具\报价系统\客户单件\5424843.igs'
FORMING_TYPE = 'forming'
MATERIAL_NAME = 'DC04'
CHORD_DEVIATION = 0.1
MAX_ELEM_SIZE = 10.0

def run():
    print("=" * 70)
    print("FormingSuite - To Forming Only")
    print("=" * 70)

    new_project()
    geometry.import_part(IGS_FILE)
    part = get_feature_by_tag('ftiTagSkin', -1)
    print(f"[INFO] Part: {part.name}")

    geom = part.geometry
    thickness = geom.thickness if hasattr(geom, 'thickness') else 2.5
    print(f"[INFO] Thickness: {thickness} mm")

    geometry.define_material(part, MATERIAL_NAME, thickness)
    geometry.define_skin_location(part, 'middle')

    create_workbench_by_type('Process')
    process.generate_mesh(CHORD_DEVIATION, MAX_ELEM_SIZE)
    print("[INFO] Mesh generated")

    tipping_file = os.path.join(os.path.dirname(IGS_FILE), 'tipping_data.json')
    if os.path.exists(tipping_file):
        with open(tipping_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        t = data['tipping_direction']
        tipping_vector = (t['x'], t['y'], t['z'])
        print(f"[INFO] Tipping from UG: {tipping_vector}")
    else:
        tipping_vector = utility.eval_tipping(geom, 0)
        tipping_vector = (-tipping_vector[0], -tipping_vector[1], -tipping_vector[2])
        print(f"[INFO] Tipping (API): {tipping_vector}")

    geometry.create_tipping(part, tipping_vector)
    tipping_attr = part.get_attribute_by_tag('ftiTagTipping', -1)

    process_type = 0 if FORMING_TYPE == 'forming' else 1
    process.define_process(process_type)
    print("[INFO] Forming type defined")

    geometry.create_flat_binder(part, tipping_attr, 0.0)
    print("[INFO] Binder created")

    activate_workbench_by_type('Forming')
    forming.solve()
    print("[INFO] Forming solved")

    save_file = r'D:\work\雄伟\模具\报价系统\客户单件\ready_for_blank.ftc'
    save_project(save_file)
    print(f"[INFO] Saved: {save_file}")
    print("\n[SUCCESS] Ready for manual blank and nesting!")

run()
