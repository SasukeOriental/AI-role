"""
Streamlit前端界面
"""
import streamlit as st
import requests
import json
from typing import Optional

# 配置
st.set_page_config(
    page_title="销售模拟训练 - AI虚拟客户",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    /* 思考气泡样式 - 类似DeepSeek */
    .thinking-bubble {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
        border-left: 4px solid #6b7280;
        border-radius: 8px;
        padding: 15px 20px;
        margin: 10px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }

    .thinking-bubble-header {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 10px;
        color: #4b5563;
        font-size: 14px;
        font-weight: 500;
    }

    .thinking-bubble-content {
        color: #374151;
        font-size: 14px;
        line-height: 1.6;
        white-space: pre-wrap;
    }

    .tot-branch {
        background: #f9fafb;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
    }

    .tot-branch-header {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-bottom: 6px;
        font-weight: 600;
        font-size: 14px;
    }

    .tot-branch-content {
        color: #4b5563;
        font-size: 13px;
        line-height: 1.5;
    }

    .confidence-bar {
        height: 4px;
        background: #e5e7eb;
        border-radius: 2px;
        margin-top: 8px;
        overflow: hidden;
    }

    .confidence-fill {
        height: 100%;
        background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 100%);
        transition: width 0.3s ease;
    }

    .selected-branch {
        border: 2px solid #6366f1;
        background: #eef2ff;
    }

    .step-number {
        display: inline-block;
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: #6366f1;
        color: white;
        text-align: center;
        line-height: 24px;
        font-size: 12px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# API配置
API_BASE_URL = "http://localhost:8000"


def init_session_state():
    """初始化会话状态"""
    if 'session_id' not in st.session_state:
        st.session_state.session_id = None
    if 'customer_role' not in st.session_state:
        st.session_state.customer_role = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'sales_stage' not in st.session_state:
        st.session_state.sales_stage = "greeting"


def get_available_roles():
    """获取可用角色"""
    try:
        response = requests.get(f"{API_BASE_URL}/roles")
        if response.status_code == 200:
            return response.json()["roles"]
    except:
        pass
    return []


def create_session(role: str) -> Optional[str]:
    """创建新会话"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/session/create",
            json={"customer_role": role}
        )
        if response.status_code == 200:
            return response.json()["session_id"]
    except Exception as e:
        st.error(f"创建会话失败: {e}")
    return None


def send_message(session_id: str, message: str, role: str, stage: str) -> dict:
    """发送消息"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/chat",
            json={
                "session_id": session_id,
                "customer_role": role,
                "message": message,
                "current_stage": stage
            }
        )
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        st.error(f"发送消息失败: {e}")
    return {}


def get_history(session_id: str) -> list:
    """获取对话历史"""
    try:
        response = requests.get(f"{API_BASE_URL}/session/{session_id}/history")
        if response.status_code == 200:
            return response.json()["history"]
    except:
        pass
    return []


def get_session_info(session_id: str) -> Optional[dict]:
    """获取会话信息"""
    try:
        response = requests.get(f"{API_BASE_URL}/session/{session_id}")
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None


def render_thinking_bubble(reasoning_steps: list, tot_branches: list):
    """渲染思考气泡 - 类似DeepSeek风格"""
    if not reasoning_steps and not tot_branches:
        return

    # CoT 思考过程
    if reasoning_steps:
        for step in reasoning_steps:
            with st.expander(f"🧠 思考过程 {step.get('step_number', '')}", expanded=False):
                st.markdown(f"""
<div class="thinking-bubble">
    <div class="thinking-bubble-header">
        <span>💭 {step.get('step_name', '思考')}</span>
    </div>
    <div class="thinking-bubble-content">
        {step.get('reasoning', '')}
    </div>
</div>
""", unsafe_allow_html=True)

                if step.get('conclusion'):
                    st.markdown(f"**结论**: {step.get('conclusion', '')}")

    # ToT 多分支决策（在关键决策点显示）
    if tot_branches:
        st.markdown("### 🌳 多路径决策分析")

        # 为每个分支创建标签页
        branch_tabs = {}
        for branch in tot_branches:
            emoji = branch.get('emoji', '📝')
            strategy = branch.get('strategy', '未知策略')
            confidence = branch.get('confidence', 0.0)
            is_selected = branch.get('branch_id') == tot_branches[0].get('branch_id')  # 第一个分支为选中

            tab_name = f"{emoji} {strategy} ({confidence:.0%})"
            branch_tabs[tab_name] = branch

        if branch_tabs:
            tabs = st.tabs(list(branch_tabs.keys()))

            for i, (tab_name, branch) in enumerate(branch_tabs.items()):
                with tabs[i]:
                    is_selected = i == 0  # 第一个标签页为选中的

                    st.markdown(f"""
<div class="tot-branch {'selected-branch' if is_selected else ''}">
    <div class="tot-branch-header">
        <span>{branch.get('emoji', '📝')}</span>
        <span>{branch.get('strategy', '')}</span>
        <span style="margin-left: auto; color: #6b7280; font-weight: normal;">置信度: {branch.get('confidence', 0):.1%}</span>
    </div>
    <div class="confidence-bar">
        <div class="confidence-fill" style="width: {branch.get('confidence', 0) * 100}%"></div>
    </div>
    <div class="tot-branch-content" style="margin-top: 12px;">
        <strong>思考过程：</strong><br>
        {branch.get('reasoning', '')}
    </div>
    <div class="tot-branch-content" style="margin-top: 10px;">
        <strong>预期回复：</strong><br>
        <em>"{branch.get('response', '')}"</em>
    </div>
    <div class="tot-branch-content" style="margin-top: 10px; color: #6b7280;">
        <strong>预期结果：</strong> {branch.get('consequence', '')}
    </div>
</div>
""", unsafe_allow_html=True)


def show_role_selection():
    """显示角色选择页面"""
    st.title("💬 销售模拟训练")
    st.markdown("---")

    st.subheader("选择客户角色")
    roles = get_available_roles()

    if not roles:
        st.warning("无法获取角色列表，请确保后端服务正在运行")
        st.info("启动后端服务: `python app/main.py`")
        return

    # 角色卡片展示
    cols = st.columns(len(roles))
    for i, role in enumerate(roles):
        with cols[i]:
            role_name = role["name"]
            role_value = role["role"]
            role_desc = role["description"][:100] + "..."

            st.markdown(f"### {role_name}")
            st.caption(role_desc)
            st.markdown(f"**关注点**: {role['core_concern']}")

            if st.button(f"选择此角色", key=f"select_{role_value}", use_container_width=True):
                session_id = create_session(role_value)
                if session_id:
                    st.session_state.session_id = session_id
                    st.session_state.customer_role = role_value
                    st.session_state.messages = []
                    st.rerun()


def show_chat_interface():
    """显示聊天界面"""
    # 获取会话信息
    session_info = get_session_info(st.session_state.session_id)

    # 侧边栏
    with st.sidebar:
        st.title("🎭 会话信息")
        roles = get_available_roles()
        current_role_name = next(
            (r["name"] for r in roles if r["role"] == st.session_state.customer_role),
            "未知角色"
        )
        st.markdown(f"**角色**: {current_role_name}")

        if session_info:
            st.markdown(f"**销售阶段**: {session_info['sales_stage']}")
            st.markdown(f"**消息数**: {session_info['message_count']}")

            # 客户内心状态
            st.subheader("🧠 客户状态")
            mind = session_info.get('customer_mind', {})
            if mind.get('current_concern'):
                st.markdown(f"**关注点**: {mind['current_concern']}")
            if mind.get('interest_level'):
                st.markdown(f"**兴趣度**: {mind['interest_level']:.0%}")

        st.markdown("---")

        # 操作按钮
        if st.button("🔄 开始新会话", use_container_width=True):
            st.session_state.session_id = None
            st.session_state.customer_role = None
            st.session_state.messages = []
            st.rerun()

    # 主界面
    st.title("💬 销售模拟对话")

    # 显示销售阶段提示
    if session_info:
        stage_name = {
            "greeting": "👋 问候阶段",
            "need_discovery": "🔍 需求探寻",
            "product_recommendation": "📦 产品推荐",
            "objection_handling": "❓ 异议处理",
            "closing": "💰 成交缔结"
        }.get(session_info['sales_stage'], "未知阶段")

        stage_color = {
            "greeting": "blue",
            "need_discovery": "orange",
            "product_recommendation": "green",
            "objection_handling": "red",
            "closing": "violet"
        }.get(session_info['sales_stage'], "gray")

        st.info(f"当前销售阶段：{stage_name}")

    # 获取历史消息
    if not st.session_state.messages:
        history = get_history(st.session_state.session_id)
        for msg in history:
            st.session_state.messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })

    # 显示对话历史
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # 聊天输入
    if prompt := st.chat_input("输入您的话术..."):
        # 显示用户消息
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 获取当前销售阶段
        current_stage = session_info['sales_stage'] if session_info else "greeting"

        # 发送消息
        with st.chat_message("assistant"):
            with st.spinner("客户思考中..."):
                response = send_message(
                    st.session_state.session_id,
                    prompt,
                    st.session_state.customer_role,
                    current_stage
                )

                if response:
                    # 显示思考气泡（在消息上方）
                    reasoning_steps = response.get("reasoning_chain", [])
                    tot_branches = response.get("tot_branches", [])

                    if reasoning_steps or tot_branches:
                        st.markdown("---")
                        render_thinking_bubble(reasoning_steps, tot_branches)
                        st.markdown("---")

                    # 显示客户回复
                    st.markdown(response.get("customer_response", ""))

                    # 添加到历史
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response.get("customer_response", "")
                    })

                    # 更新销售阶段
                    st.session_state.sales_stage = response.get("sales_stage", "greeting")


def main():
    """主函数"""
    init_session_state()

    # 如果没有会话，显示角色选择页面
    if st.session_state.session_id is None:
        show_role_selection()
    else:
        show_chat_interface()


if __name__ == "__main__":
    main()
