"""
记忆管理模块
"""
from typing import List, Dict, Optional
from models.schemas import Message, ConversationState


class ConversationMemory:
    """对话记忆管理"""

    def __init__(self, max_history: int = 20, max_reasoning: int = 10, max_tot_branches: int = 6):
        self.max_history = max_history        # 最大对话历史条数
        self.max_reasoning = max_reasoning    # 最大推理步骤数量
        self.max_tot_branches = max_tot_branches  # 最大ToT分支数量
        self.sessions: Dict[str, ConversationState] = {}

    def create_session(
        self,
        session_id: str,
        customer_role: str,
        initial_stage: str = "greeting"
    ) -> ConversationState:
        """创建新会话"""
        from models.schemas import CustomerRole, SalesStage, CustomerMind
        from models.products import format_products_for_prompt

        session = ConversationState(
            session_id=session_id,
            customer_role=CustomerRole(customer_role),
            sales_stage=SalesStage(initial_stage),
            customer_mind=CustomerMind(),
            conversation_active=True
        )
        self.sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[ConversationState]:
        """获取会话"""
        return self.sessions.get(session_id)

    def add_message(self, session_id: str, role: str, content: str) -> None:
        """添加消息到会话"""
        session = self.get_session(session_id)
        if session:
            import datetime
            message = Message(
                role=role,
                content=content,
                timestamp=datetime.datetime.now().isoformat()
            )
            session.messages.append(message)
            # 限制历史长度
            if len(session.messages) > self.max_history:
                session.messages = session.messages[-self.max_history:]

    def update_stage(self, session_id: str, new_stage: str) -> None:
        """更新销售阶段"""
        session = self.get_session(session_id)
        if session:
            from models.schemas import SalesStage
            session.sales_stage = SalesStage(new_stage)

    def update_customer_mind(
        self,
        session_id: str,
        **kwargs
    ) -> None:
        """更新客户内心状态"""
        session = self.get_session(session_id)
        if session:
            for key, value in kwargs.items():
                if hasattr(session.customer_mind, key):
                    setattr(session.customer_mind, key, value)

    def add_reasoning_step(
        self,
        session_id: str,
        step_number: int,
        step_name: str,
        reasoning: str,
        conclusion: str
    ) -> None:
        """添加推理步骤（带记忆压缩）"""
        session = self.get_session(session_id)
        if session:
            from models.schemas import ReasoningStep
            step = ReasoningStep(
                step_number=step_number,
                step_name=step_name,
                reasoning=reasoning,
                conclusion=conclusion
            )
            session.reasoning_chain.append(step)

            # 记忆压缩：保留最近的推理步骤
            if len(session.reasoning_chain) > self.max_reasoning:
                # 保留最近的推理步骤，旧的被压缩
                session.reasoning_chain = session.reasoning_chain[-self.max_reasoning:]

    def add_tot_branch(
        self,
        session_id: str,
        branch
    ) -> None:
        """添加ToT决策分支（带记忆压缩）"""
        session = self.get_session(session_id)
        if session:
            session.tot_branches.append(branch)

            # 记忆压缩：保留最近的ToT分支（每次调用会清空旧分支再添加）
            if len(session.tot_branches) > self.max_tot_branches:
                session.tot_branches = session.tot_branches[-self.max_tot_branches:]

    def clear_old_tot_branches(self, session_id: str) -> None:
        """清除旧的ToT分支（在每次新对话前调用）"""
        session = self.get_session(session_id)
        if session:
            session.tot_branches.clear()

    def end_conversation(self, session_id: str) -> None:
        """结束对话"""
        session = self.get_session(session_id)
        if session:
            session.conversation_active = False

    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False


# 全局记忆实例
memory = ConversationMemory()
