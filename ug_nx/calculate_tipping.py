# -*- coding: utf-8 -*-
"""
UG NX 冲压方向计算工具 (Python Journal)
功能：读取STP文件，找到最大面积的面，计算冲压方向，输出到JSON
"""

import NXOpen
import NXOpen.UF as UF
import json
import os
import sys

def main():
    try:
        # 获取 Session
        theSession = NXOpen.Session.GetSession()
        theUfSession = UF.UFSession.GetUFSession()

        print("=" * 80)
        print("UG NX 冲压方向计算工具")
        print("=" * 80)

        # 配置
        inputDir = r"D:\work\雄伟\模具\报价系统\客户单件"
        inputFile = os.path.join(inputDir, "5424843.stp")
        outputFile = os.path.join(inputDir, "tipping_data.json")

        # 检查输入文件
        if not os.path.exists(inputFile):
            print(f"[ERROR] 输入文件不存在: {inputFile}")
            return

        # 打开文件
        print(f"[INFO] 打开文件: {inputFile}")

        partLoadStatus = NXOpen.PartLoadStatus()
        workPart = theSession.Parts.OpenBaseDisplay(inputFile, partLoadStatus)

        if workPart is None:
            print("[ERROR] 无法打开文件")
            return

        print(f"[INFO] 文件打开成功: {workPart.Leaf}")

        # 计算冲压方向
        print("\n[INFO] 开始计算冲压方向...")
        tippingDirection = calculateTippingDirection(workPart, theUfSession)

        if tippingDirection is None:
            print("[ERROR] 计算冲压方向失败")
            return

        print(f"[INFO] 冲压方向: ({tippingDirection[0]:.6f}, {tippingDirection[1]:.6f}, {tippingDirection[2]:.6f})")

        # 输出到JSON
        print(f"\n[INFO] 输出到: {outputFile}")
        writeJson(outputFile, "5424843", tippingDirection)

        print("\n" + "=" * 80)
        print("[SUCCESS] 计算完成！")
        print("=" * 80)

    except Exception as ex:
        print(f"[ERROR] {str(ex)}")
        import traceback
        traceback.print_exc()


def calculateTippingDirection(workPart, theUfSession):
    """计算冲压方向 - 找到最大面积的面，返回其法向量"""
    try:
        maxAreaFace = None
        maxArea = 0.0

        print("[INFO] 扫描所有面...")

        # 遍历所有面
        for face in workPart.Faces:
            try:
                # 获取面积
                area = getFaceArea(face, theUfSession)

                if area > maxArea:
                    maxArea = area
                    maxAreaFace = face
            except:
                # 忽略无法计算的面
                continue

        if maxAreaFace is None:
            print("[ERROR] 未找到有效的面")
            return None

        print(f"[INFO] 最大面积: {maxArea:.2f} mm²")

        # 获取法向量
        normal = getFaceNormal(maxAreaFace, theUfSession)

        # 标准化
        length = (normal[0]**2 + normal[1]**2 + normal[2]**2)**0.5
        if length > 0.0001:
            normal = (normal[0]/length, normal[1]/length, normal[2]/length)

        return normal

    except Exception as ex:
        print(f"[ERROR] 计算冲压方向时出错: {str(ex)}")
        return None


def getFaceArea(face, theUfSession):
    """获取面的面积"""
    try:
        faceTag = int(face.Tag)
        accuracy = [0.0, 0.0]
        area = 0.0

        theUfSession.Modl.AskFaceArea(faceTag, accuracy, area)

        return area
    except:
        return 0.0


def getFaceNormal(face, theUfSession):
    """获取面的法向量"""
    try:
        # 对于平面，直接返回平面法向量
        if face.SolidFaceType == NXOpen.Face.FaceType.Planar:
            planarFace = NXOpen.PlanarFace.Cast(face)
            normal = planarFace.Normal
            return (normal.X, normal.Y, normal.Z)

        # 对于其他类型的面，获取中心点的法向量
        box = face.GetBox()
        center = NXOpen.Point3d(
            (box.MinCorner.X + box.MaxCorner.X) / 2.0,
            (box.MinCorner.Y + box.MaxCorner.Y) / 2.0,
            (box.MinCorner.Z + box.MaxCorner.Z) / 2.0
        )

        # 找到面上最近的点
        pointOnFace = NXOpen.Point3d()
        uvs = [0.0, 0.0]

        theUfSession.Modl.AskFaceClosestPoint(
            int(face.Tag),
            center.X, center.Y, center.Z,
            pointOnFace.X, pointOnFace.Y, pointOnFace.Z,
            uvs[0], uvs[1]
        )

        # 获取该点的法向量
        pt = [0.0, 0.0, 0.0]
        normal = [0.0, 0.0, 0.0]
        u1 = uvs[0]
        u2 = uvs[0]
        v1 = uvs[1]
        v2 = uvs[1]

        theUfSession.Modl.AskFaceProps(
            int(face.Tag), u1, v1, pt, normal, None, None, None, None
        )

        return (normal[0], normal[1], normal[2])

    except Exception as ex:
        print(f"[WARN] 获取法向量失败: {str(ex)}")
        return (0.0, 0.0, 1.0)


def writeJson(filePath, partName, tipping):
    """写入JSON文件"""
    data = {
        "file_name": partName + ".stp",
        "part_name": partName,
        "tipping_direction": {
            "x": round(tipping[0], 6),
            "y": round(tipping[1], 6),
            "z": round(tipping[2], 6),
            "description": "冲压方向 - 最大面积面的法向量"
        },
        "binder_info": {
            "source": "largest_area_face",
            "description": "最大面积面作为压料面"
        }
    }

    with open(filePath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


if __name__ == '__main__':
    main()
