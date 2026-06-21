# Unity UI 启动指南

### 1. 启动 Python 后端
```powershell
cd orchestrator
python cli.py serve
# → http://127.0.0.1:8080
```

### 2. 打开 Unity 项目
- 启动 Unity Hub
- 点击 "Add project from disk"
- 选择 `orchestrator/unity/` 目录
- 等待 Unity 导入

### 3. 设置场景
- `Assets/Scenes/` → 右键 → Create → Scene → 命名 Main
- 双击打开 Main 场景
- 右键 Hierarchy → UI Toolkit → UI Document
  - Inspector 中 Source Asset 选 `Assets/UI/MainPanel.uxml`
- 选中 UIDocument GameObject → Add Component → 搜索 MainPanel 添加

### 4. 运行
- 点击 Unity 顶部 Play 按钮
- 左侧填 Provider / API Key / Model
- 下方输入任务 → 发送
