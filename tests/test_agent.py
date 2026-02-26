"""
智能体测试脚本
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.schemas import ChatRequest, CustomerRole, SalesStage
from agents.customer_agent import agent
from config.settings import settings


def test_agent_creation():
    """测试智能体创建"""
    print("=" * 60)
    print("测试智能体创建")
    print("=" * 60)

    # 测试不同角色的会话创建
    for role in CustomerRole:
        session_id = agent.create_session(role)
        print(f"创建会话: {session_id} (角色: {role.value})")

        # 获取会话状态
        state = agent.get_session_state(session_id)
        print(f"会话状态: {state}")

    print("\n智能体创建测试通过！")


def test_single_chat():
    """测试单次对话"""
    print("\n" + "=" * 60)
    print("测试单次对话")
    print("=" * 60)

    # 创建会话
    session_id = agent.create_session(CustomerRole.BUDGET_SENSITIVE)
    print(f"会话ID: {session_id}")

    # 测试消息
    test_messages = [
        "您好，欢迎光临！有什么可以帮您的？",
        "您想要什么样的手镯呢？",
        "我们有几款产品，您预算大概是多少？"
    ]

    for msg in test_messages:
        request = ChatRequest(
            session_id=session_id,
            customer_role=CustomerRole.BUDGET_SENSITIVE,
            message=msg,
            current_stage=SalesStage.NEED_DISCOVERY
        )

        print(f"\n销售人员: {msg}")
        response = agent.chat(request)
        print(f"客户回复: {response.customer_response}")
        print(f"销售阶段: {response.sales_stage}")
        print(f"当前关注点: {response.customer_mind.current_concern}")

    print("\n单次对话测试通过！")


def test_all_roles():
    """测试所有角色的对话"""
    print("\n" + "=" * 60)
    print("测试所有角色的对话")
    print("=" * 60)

    test_message = "你好，我想看看黄金手镯，有什么推荐吗？"

    for role in CustomerRole:
        print(f"\n--- {role.value} ---")

        session_id = agent.create_session(role)

        request = ChatRequest(
            session_id=session_id,
            customer_role=role,
            message=test_message,
            current_stage=SalesStage.PRODUCT_RECOMMENDATION
        )

        response = agent.chat(request)
        print(f"客户回复: {response.customer_response}")
        print(f"关注点: {response.customer_mind.current_concern}")

    print("\n所有角色对话测试通过！")


if __name__ == "__main__":
    if not settings.anthropic_api_key:
        print("⚠️  警告: 未设置ANTHROPIC_API_KEY")
        print("请在.env文件中设置API密钥")
        sys.exit(1)

    try:
        test_agent_creation()
        test_single_chat()
        test_all_roles()
        print("\n" + "=" * 60)
        print("所有测试通过！")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
