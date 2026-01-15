# 快速开始指南

## 安装

无需安装，纯 Python 脚本。

## 快速使用

### 1. 准备文件

将你的 STP 文件放到工作目录：
```
D:\work\客户单件\
└── 5424843.stp
```

### 2. 运行 UG 计算冲压方向

在命令行执行：
```bash
D:\work\NXCalculateTipping\run.bat
```

或手动运行：
```bash
"C:\Program Files\Siemens\NX 10.0\UGII\ugraf.exe" -batch -nographics -script "D:\work\NXCalculateTipping\calculate_tipping.py"
```

### 3. 运行 FormingSuite 分析

1. 打开 FormingSuite
2. 打开 Python 控制台（Ctrl+Shift+P）
3. 执行：
```python
exec(open(r'D:\work\FormingSuite-Automation\scripts\forming_to_forming_only.py', encoding='utf-8').read())
```

### 4. 手动完成后续步骤

在 FormingSuite GUI 中：
1. 打开 `ready_for_blank.ftc`
2. 创建料片并导出 IGS
3. 创建排样并导出 DXF

## 配置修改

### 修改输入文件路径

编辑 `scripts/forming_to_forming_only.py`：
```python
IGS_FILE = r'D:\你的路径\零件.igs'
```

### 修改成形类型

```python
FORMING_TYPE = 'forming'  # 成形模
# 或
FORMING_TYPE = 'draw'     # 拉延模
```

### 修改材料

```python
MATERIAL_NAME = 'DC04'    # 材料牌号
```

## 常见问题

### Q: 冲压方向计算错误？

A: 检查 `tipping_data.json` 文件：
```json
{
  "tipping_direction": {
    "x": 0.0,
    "y": 0.0,
    "z": 1.0
  }
}
```

### Q: 料厚不对？

A: 脚本会自动从几何体获取料厚，无需手动设置。

### Q: 能否完全自动化？

A: 目前受 FormingSuite API 限制，料片和排样需手动完成。

## 输出说明

### 项目文件

- `ready_for_blank.ftc` - 成形求解完成，等待创建料片

### 需手动导出

- `零件_blank.igs` - 料片轮廓
- `零件_nesting.dxf` - 排样图
