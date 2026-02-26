# 销售模拟训练系统 - AI虚拟客户

基于 LangChain/LangGraph 和 Claude API 构建的销售训练模拟系统，用于帮助销售人员练习销售技巧。

## 功能特性

### 核心功能（必做）
- ✅ 三种客户角色：预算敏感型、追求独特设计型、犹豫不决型
- ✅ 完整销售流程：需求探寻 → 产品推荐 → 异议处理 → 成交缔结
- ✅ 基于 LangGraph 的智能体状态机
- ✅ CoT (Chain of Thought) 推理过程展示
- ✅ Web 交互界面（Streamlit + FastAPI）

### 进阶功能（选做）
- 🔄 ToT (Tree of Thoughts) 多路径决策（框架已搭建）

## 项目结构

```
dingdinglearning/
├── app/                    # FastAPI 应用
│   └── main.py             # API 入口
├── agents/                 # 智能体模块
│   ├── customer_agent.py   # 客户智能体
│   ├── graph.py            # LangGraph 状态机
│   └── memory.py           # 记忆管理
├── prompts/                # Prompt 定义
│   ├── customer_roles.py   # 角色Prompt
│   ├── sales_stages.py     # 销售阶段Prompt
│   └── reasoning.py        # CoT/ToT推理Prompt
├── models/                 # 数据模型
│   ├── schemas.py          # Pydantic模型
│   └── products.py         # 产品数据
├── config/                 # 配置
│   └── settings.py         # 配置管理
├── ui/                     # Streamlit 前端
│   └── streamlit_app.py    # Web界面
├── tests/                  # 测试
│   ├── test_prompts.py     # Prompt测试
│   └── test_agent.py       # 智能体测试
└── requirements.txt        # 依赖列表
```

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置 API 密钥

复制 `.env.example` 为 `.env`，并填入你的 Claude API 密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件：
```
ANTHROPIC_API_KEY=your_api_key_here
```

### 3. 启动后端服务

```bash
python app/main.py
```

后端将在 `http://localhost:8000` 运行

### 4. 启动前端界面

新开一个终端：

```bash
streamlit run ui/streamlit_app.py
```

前端将在 `http://localhost:8501` 打开

## 使用说明

### 1. 选择客户角色
在首页选择要扮演的客户角色：
- 📊 **预算敏感型**：关注价格、性价比、优惠
- 🎨 **追求独特设计型**：关注工艺、独特性、艺术感
- 🤔 **犹豫不决型**：关注售后保障、需要确认

### 2. 开始对话
输入销售话术，AI 客户会根据其角色特征和当前销售阶段做出回应

### 3. 查看推理过程
点击"查看推理过程"可以查看客户的 CoT 决策推理步骤

### 4. 监控客户状态
侧边栏实时显示：
- 当前销售阶段
- 客户关注点
- 兴趣度等内心状态

## API 文档

启动后端后，访问 `http://localhost:8000/docs` 查看完整的 API 文档。

### 主要 API 端点

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/` | 服务状态 |
| GET | `/roles` | 获取所有角色 |
| POST | `/session/create` | 创建新会话 |
| POST | `/chat` | 发送消息 |
| GET | `/session/{id}` | 获取会话状态 |
| DELETE | `/session/{id}` | 删除会话 |

## 测试

### 测试 Prompt
```bash
python tests/test_prompts.py
```

### 测试智能体
```bash
python tests/test_agent.py
```

## 技术架构

```
┌─────────────────────────────────────┐
│         Streamlit UI (前端)         │
└──────────────┬──────────────────────┘
               │ HTTP
┌──────────────┴──────────────────────┐
│       FastAPI (后端服务)            │
└──────────────┬──────────────────────┘
               │
┌──────────────┴──────────────────────┐
│   CustomerAgent (智能体业务层)       │
└──────────────┬──────────────────────┘
               │
┌──────────────┴──────────────────────┐
│   LangGraph State Machine (状态机)   │
│   - analyze_input                   │
│   - reason (CoT推理)                 │
│   - generate_response               │
│   - update_stage                    │
└──────────────┬──────────────────────┘
               │
┌──────────────┴──────────────────────┐
│   Claude API (LLM)                  │
└─────────────────────────────────────┘
```

## 考核点对照

| 考核点 | 实现位置 |
|--------|----------|
| 业务场景理解 | README.md, 架构设计 |
| Prompt设计能力 | `prompts/` 目录 |
| Python/LangChain/LangGraph | `agents/` 目录 |
| 架构思维 | 分层架构设计 |
| CoT推理 | `prompts/reasoning.py`, `agents/graph.py` |

## 注意事项

1. 确保 Claude API 密钥有效且有足够额度
2. 首次运行会下载依赖，可能需要一些时间
3. 如果遇到连接问题，检查防火墙设置

## License

MIT
