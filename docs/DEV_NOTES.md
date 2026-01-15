# 开发笔记

## 项目背景

这个项目用于自动化 FormingSuite 冲压成形分析流程。

**解决的核心问题：**
- FormingSuite Python API 对 Blanking 和 Nesting 的支持有限
- 需要手动在 GUI 中完成料片定义和排样
- UG NX 可以用于计算冲压方向（基于最大面积面）

## 技术决策记录

### 为什么使用 UG NX 计算冲压方向？

FormingSuite 的 `utility.eval_tipping()` 返回的是法向量的反方向，但：
1. 可能不是用户期望的"最大面积面"法向量
2. 用户需要更精确的控制

UG NX 的优势：
- 完整的几何 API，可以遍历所有面
- 可以计算每个面的面积
- 可以获取面的法向量

### 为什么脚本只运行到成形求解？

**原因：** FormingSuite Python API 限制
- `blanking.define_uniform_addendum()` - 执行但不创建几何
- `nesting.solve()` - 执行但不创建几何
- `blanking.export_blank()` - 空操作，不创建文件
- `nesting.export_layout()` - 空操作，不创建文件

即使在 GUI 内部运行脚本，这些问题依然存在。

### 冲压方向计算方法

**UG NX 方法：**
1. 读取 STP 文件
2. 遍历所有面
3. 计算每个面的面积
4. 找到面积最大的面
5. 获取该面的法向量

**输出：** `tipping_data.json`
```json
{
  "tipping_direction": {
    "x": 0.0,
    "y": 0.0,
    "z": 1.0
  }
}
```

## 已知问题和限制

### FormingSuite API 限制

1. **工作台初始化失败（外部模式）**
   - 错误：`createWorkbenchByType:Type is wrong!`
   - 影响：功能仍可执行，但特征树不显示节点

2. **Blanking 无法创建几何**
   - 函数：`blanking.define_uniform_addendum(part, 5.0, 0)`
   - 结果：特征标记创建，但无实际几何

3. **Nesting 无法创建几何**
   - 函数：`nesting.solve(251)`
   - 结果：特征标记创建，但无实际几何

4. **导出功能无效**
   - `blanking.export_blank()` - 不创建文件
   - `nesting.export_layout()` - 不创建文件

### 解决方案

**半自动化流程：**
1. UG 计算冲压方向 → `tipping_data.json`
2. FormingSuite 脚本 → 运行到成形求解 → `ready_for_blank.ftc`
3. 手动 GUI 操作 → 创建料片和排样

## 文件说明

### ug_nx/calculate_tipping.py

**功能：** 计算冲压方向

**输入：** STP 文件路径（硬编码）

**输出：** `tipping_data.json`

**运行方式：**
```bash
ugraf.exe -batch -nographics -script calculate_tipping.py
```

**注意事项：**
- STP 文件路径硬编码在脚本中
- 需要根据实际零件修改路径
- 输出文件固定为 `tipping_data.json`

### scripts/forming_to_forming_only.py

**功能：** 运行成形分析到成形求解

**流程：**
1. 导入 IGS 文件
2. 定义材料（自动获取料厚）
3. 生成网格
4. 设置冲压方向（读取外部数据）
5. 定义成形工艺
6. 创建压料面
7. 求解成形
8. 保存项目

**输出：** `ready_for_blank.ftc`

**运行方式：**
```python
exec(open('forming_to_forming_only.py', encoding='utf-8').read())
```

## 系统信息

### UG NX 10.0

**安装路径：** `C:\Program Files\Siemens\NX 10.0`

**关键文件：**
- 可执行文件：`UGII\ugraf.exe`
- Python API：`UGII\managed\NXOpen.dll`
- Journal 目录：`UGOPEN\`

### FormingSuite 2023.2.0

**安装路径：** `C:\Program Files\FTI\FormingSuite\2023.2.0`

**关键文件：**
- 可执行文件：`FS.exe`
- Python：3.10.8（内置）

## 测试记录

### 测试零件：5424843

**料厚：** 2.5 mm（系统自动计算）

**冲压方向：** (0.0, 0.0, 1.0)

**验证：** 与手动操作结果一致

### API 测试结果

| 功能 | 外部模式 | GUI 内部 | 备注 |
|------|----------|----------|------|
| 导入零件 | ✅ | ✅ | - |
| 定义材料 | ✅ | ✅ | - |
| 生成网格 | ✅ | ✅ | - |
| 冲压方向 | ✅ | ✅ | - |
| 压料面 | ✅ | ✅ | - |
| 成形求解 | ✅ | ✅ | - |
| 料片定义 | ❌ | ❌ | 特征创建但无几何 |
| 排样 | ❌ | ❌ | 特征创建但无几何 |
| 导出 IGS/DXF | ❌ | ❌ | 空操作 |

## 未来改进方向

### 可能的 API 改进

1. **探索其他 API 组合**
   - 尝试 `geometry.create_silhouette_binder()`
   - 尝试 `addendum` 模块的函数

2. **文件格式转换**
   - 研究 FTC 文件格式
   - 尝试直接修改项目文件

3. **GUI 自动化**
   - 使用 PyAutoGUI 模拟鼠标操作
   - 使用 Windows API 发送消息

### 功能扩展

1. **批处理支持**
   - 处理整个文件夹的零件
   - 生成汇总报告

2. **参数优化**
   - 自动调整搭边值
   - 优化材料利用率

3. **结果分析**
   - 提取重量信息
   - 生成工艺报告

## 联系信息

- GitHub: https://github.com/lynphoenix/FormingSuite-Automation
- 开发日期: 2025-01-15
