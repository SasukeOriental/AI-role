"""
客户智能体主文件
"""
from typing import Optional, List
import uuid
from langgraph.graph import StateGraph

from models.schemas import (
    CustomerRole,
    SalesStage,
    ChatRequest,
    ChatResponse,
    ReasoningStep,
    DecisionBranch,
    CustomerMind
)
from config.settings import settings
from agents.memory import memory
from agents.graph import create_customer_graph


class CustomerAgent:
    """AI虚拟客户智能体"""

    def __init__(self):
        self.graph = None
        self._initialize_graph()

    def _initialize_graph(self):
        """初始化LangGraph"""
        try:
            self.graph = create_customer_graph(
                model_name=settings.anthropic_model,
                api_key=settings.anthropic_api_key,
                base_url=settings.base_url
            )
        except Exception as e:
            print(f"初始化图时出错: {e}")

    def create_session(
        self,
        customer_role: CustomerRole,
        session_id: Optional[str] = None
    ) -> str:
        """创建新会话"""
        if session_id is None:
            session_id = str(uuid.uuid4())

        session = memory.create_session(
            session_id=session_id,
            customer_role=customer_role.value,
            initial_stage=SalesStage.GREETING.value
        )
        return session_id

    def chat(self, request: ChatRequest) -> ChatResponse:
        """处理聊天请求"""
        # 确保会话存在
        session = memory.get_session(request.session_id)
        if session is None:
            self.create_session(request.customer_role, request.session_id)
            session = memory.get_session(request.session_id)

        # 获取历史对话并转换为messages格式
        conversation_history = []
        for msg in session.messages:
            # 转换角色名称：user -> user, assistant -> model (LLM API格式)
            role = "user" if msg.role == "user" else "model"
            conversation_history.append({"role": role, "content": msg.content})

        # 执行图
        initial_state = {
            "messages": conversation_history,  # 传递历史对话
            "session_id": request.session_id,
            "customer_role": request.customer_role.value,
            "sales_stage": request.current_stage.value if request.current_stage else SalesStage.GREETING.value,
            "sales_message": request.message,
            "reasoning_result": {},
            "tot_result": {},
            "final_response": "",
            "should_continue": True
        }

        try:
            if self.graph:
                result = self.graph.invoke(initial_state)
                final_response = result.get("final_response", "")
                reasoning = result.get("reasoning_result", {})
                sales_stage = SalesStage(result.get("sales_stage", SalesStage.NEED_DISCOVERY.value))
            else:
                # 如果图未初始化，返回简单响应
                final_response = "好的，我在听。"
                reasoning = {
                    "thought_process": "等待销售人员进一步介绍",
                    "current_concern": "了解产品信息",
                    "interest_level": 0.5
                }
                sales_stage = SalesStage.NEED_DISCOVERY

            # 获取更新后的会话状态
            updated_session = memory.get_session(request.session_id)

            # 构建推理步骤
            reasoning_steps = []
            if updated_session and updated_session.reasoning_chain:
                reasoning_steps = updated_session.reasoning_chain
            elif reasoning:
                step = ReasoningStep(
                    step_number=1,
                    step_name="客户思考",
                    reasoning=reasoning.get("thought_process", ""),
                    conclusion=reasoning.get("response", final_response)
                )
                reasoning_steps = [step]

            # 获取ToT分支
            tot_branches = []
            if updated_session and updated_session.tot_branches:
                tot_branches = updated_session.tot_branches

            return ChatResponse(
                session_id=request.session_id,
                customer_role=request.customer_role,
                sales_stage=sales_stage,
                customer_response=final_response,
                reasoning_chain=reasoning_steps,
                tot_branches=tot_branches,
                customer_mind=updated_session.customer_mind if updated_session else CustomerMind(),
                conversation_active=updated_session.conversation_active if updated_session else True
            )
        except Exception as e:
            print(f"聊天处理出错: {e}")
            return ChatResponse(
                session_id=request.session_id,
                customer_role=request.customer_role,
                sales_stage=SalesStage.NEED_DISCOVERY,
                customer_response="不好意思，我刚才没听清，能再说一遍吗？",
                reasoning_chain=[],
                tot_branches=[],
                customer_mind=CustomerMind(),
                conversation_active=True
            )

    def get_session_state(self, session_id: str) -> Optional[dict]:
        """获取会话状态"""
        session = memory.get_session(session_id)
        if session:
            return {
                "session_id": session.session_id,
                "customer_role": session.customer_role,
                "sales_stage": session.sales_stage,
                "customer_mind": session.customer_mind,
                "conversation_active": session.conversation_active,
                "message_count": len(session.messages)
            }
        return None

    def get_conversation_history(self, session_id: str) -> List[dict]:
        """获取对话历史"""
        session = memory.get_session(session_id)
        if session:
            return [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp
                }
                for msg in session.messages
            ]
        return []

    def end_session(self, session_id: str) -> bool:
        """结束会话"""
        memory.end_conversation(session_id)
        return True

    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        return memory.delete_session(session_id)


# 全局智能体实例
agent = CustomerAgent()
