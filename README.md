# FormingSuite 成形仿真自动化工具

用于自动化 FormingSuite 冲压成形分析的脚本工具集。

## 功能概述

- ✅ 自动获取零件料厚
- ✅ UG NX 计算冲压方向（基于最大面积面）
- ✅ 自动定义材料
- ✅ 自动生成网格
- ✅ 自动设置冲压方向
- ✅ 自动定义压料面
- ✅ 自动求解成形
- ⚠️  料片定义（需手动完成）
- ⚠️  排样（需手动完成）

## 目录结构

```
FormingSuite-Automation/
├── ug_nx/                    # UG NX 脚本
│   └── calculate_tipping.py # 冲压方向计算工具
├── scripts/                  # FormingSuite 脚本
│   ├── forming_to_forming_only.py    # 运行到成形求解
│   └── forming_use_external_tipping.py # 使用外部冲压方向
├── docs/                     # 文档
└── README.md                 # 本文件
```

## 使用流程

### 第一步：UG 计算冲压方向

使用 UG NX 找到零件最大面积的面，计算其法向量作为冲压方向。

**输入：** `5424843.stp` (或任何 STP 文件)
**输出：** `tipping_data.json`

```json
{
  "file_name": "5424843.stp",
  "part_name": "5424843",
  "tipping_direction": {
    "x": 0.0,
    "y": 0.0,
    "z": 1.0
  }
}
```

### 第二步：FormingSuite 成形分析

自动完成材料定义到成形求解的所有步骤。

**运行方式：**

在 FormingSuite Python 控制台执行：
```python
exec(open('scripts/forming_to_forming_only.py', encoding='utf-8').read())
```

**完成步骤：**
1. 导入 IGS 文件
2. 定义材料（系统自动获取料厚）
3. 生成网格
4. 设置冲压方向（读取 UG 计算结果）
5. 定义成形工艺
6. 创建压料面
7. 求解成形

**输出：** `ready_for_blank.ftc`

### 第三步：手动完成料片和排样

由于 FormingSuite Python API 限制，以下步骤需手动在 GUI 中完成：

1. **打开项目：** `ready_for_blank.ftc`
2. **创建料片：**
   - 切换到 Blanking 工作台
   - 定义料片
   - 导出 blank.igs
3. **创建排样：**
   - 切换到 Nesting 工作台
   - 设置排样参数
   - 求解排样
   - 导出 nesting.dxf

## 配置文件

### 脚本配置

编辑 `scripts/forming_to_forming_only.py` 修改配置：

```python
IGS_FILE = r'路径\零件.igs'           # 输入 IGS 文件
FORMING_TYPE = 'forming'               # 'forming' 成形模 或 'draw' 拉延模
MATERIAL_NAME = 'DC04'                # 材料类型
CHORD_DEVIATION = 0.1                 # 弦偏差 (mm)
MAX_ELEM_SIZE = 10.0                  # 最大单元尺寸 (mm)
```

## 已知限制

1. **Blanking API 限制**
   - `blanking.define_uniform_addendum()` 执行但无法创建实际几何
   - 需手动在 GUI 中创建料片

2. **Nesting API 限制**
   - `nesting.solve()` 执行但无法创建实际几何
   - 需手动在 GUI 中创建排样

3. **导出功能限制**
   - `blanking.export_blank()` 和 `nesting.export_layout()` 为空操作
   - 无法通过 API 导出 blank.igs 和 nesting.dxf

## 系统要求

- **UG NX:** 10.0 或更高版本
- **FormingSuite:** 2023.2 或更高版本
- **Python:** 3.10.8 (FormingSuite 内置)

## 文件说明

### UG NX 脚本

- **calculate_tipping.py**: 冲压方向计算工具
  - 读取 STP 文件
  - 遍历所有面找到最大面积的面
  - 计算该面的法向量
  - 输出到 JSON 文件

### FormingSuite 脚本

- **forming_to_forming_only.py**: 自动运行到成形求解
  - 使用 UG 计算的冲压方向
  - 完成所有前置步骤
  - 保存项目供手动后续操作

- **forming_use_external_tipping.py**: 使用外部冲压数据的示例

## 技术细节

### 冲压方向计算

UG NX 通过以下步骤计算冲压方向：
1. 打开 STP 文件
2. 遍历所有面获取面积
3. 找到面积最大的面
4. 获取该面的法向量
5. 标准化并输出

### 料厚获取

FormingSuite 自动从几何体获取料厚：
```python
geom = part.geometry
thickness = geom.thickness  # 系统自动计算
```

### 坐标系说明

- UG 计算的法向量是从面指向外
- FormingSuite 的冲压方向是从上往下
- 两者方向相反，无需额外处理

## 示例

### 输入文件

```
客户单件/
├── 5424843.stp          # 原始 3D 模型
└── 5424843.igs         # 转换后的 IGS 文件
```

### 中间文件

```
客户单件/
├── tipping_data.json    # UG 计算的冲压方向
└── ready_for_blank.ftc  # 成形求解后的项目
```

### 输出文件

```
客户单件/
├── 5424843_blank.igs    # 料片轮廓（手动导出）
└── 5424843_nesting.dxf  # 排样图（手动导出）
```

## 故障排除

### UG 脚本无法运行

确保：
1. NX 10.0 已正确安装
2. STP 文件路径正确
3. 有写入权限

### FormingSuite 脚本编码错误

使用以下命令运行：
```python
exec(open('script_path.py', encoding='utf-8').read())
```

### 冲压方向不正确

检查 `tipping_data.json` 文件内容，确保：
- x, y, z 值在 -1.0 到 1.0 之间
- 向量已标准化（长度为 1）

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request。

## 更新日志

### v0.1.0 (2025-01-15)
- 初始版本
- UG 冲压方向计算
- FormingSuite 自动化脚本
- 支持自动料厚获取
