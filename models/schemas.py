"""
数据模型定义
"""
from typing import List, Optional, Literal
from pydantic import BaseModel, Field
from enum import Enum


class CustomerRole(str, Enum):
    """客户角色类型"""
    BUDGET_SENSITIVE = "budget_sensitive"      # 预算敏感型
    DESIGN_FOCUSED = "design_focused"          # 追求独特设计型
    INDECISIVE = "indecisive"                  # 犹豫不决型


class SalesStage(str, Enum):
    """销售阶段"""
    GREETING = "greeting"                      # 问候阶段
    NEED_DISCOVERY = "need_discovery"          # 需求探寻
    PRODUCT_RECOMMENDATION = "product_recommendation"  # 产品推荐
    OBJECTION_HANDLING = "objection_handling"  # 异议处理
    CLOSING = "closing"                        # 成交缔结


class Message(BaseModel):
    """对话消息"""
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: Optional[str] = None


class ReasoningStep(BaseModel):
    """CoT推理步骤"""
    step_number: int
    step_name: str
    reasoning: str
    conclusion: str


class DecisionBranch(BaseModel):
    """ToT决策分支"""
    branch_id: str
    strategy: str
    reasoning: str
    response: str
    confidence: float = Field(ge=0, le=1)


class CustomerMind(BaseModel):
    """客户内心状态"""
    current_concern: Optional[str] = None          # 当前关注点
    interest_level: float = Field(default=0.5, ge=0, le=1)  # 兴趣程度
    price_acceptance: float = Field(default=0.5, ge=0, le=1)  # 价格接受度
    design_satisfaction: float = Field(default=0.5, ge=0, le=1)  # 设计满意度
    trust_level: float = Field(default=0.5, ge=0, le=1)  # 信任度


class ConversationState(BaseModel):
    """会话状态"""
    session_id: str
    customer_role: CustomerRole
    sales_stage: SalesStage
    messages: List[Message] = []
    customer_mind: CustomerMind = CustomerMind()
    reasoning_chain: List[ReasoningStep] = []
    tot_branches: List[DecisionBranch] = []
    conversation_active: bool = True


class ChatRequest(BaseModel):
    """聊天请求"""
    session_id: str
    customer_role: CustomerRole
    message: str
    current_stage: Optional[SalesStage] = SalesStage.GREETING


class ChatResponse(BaseModel):
    """聊天响应"""
    session_id: str
    customer_role: CustomerRole
    sales_stage: SalesStage
    customer_response: str
    reasoning_chain: List[ReasoningStep]
    tot_branches: List[DecisionBranch] = []
    customer_mind: CustomerMind
    conversation_active: bool


class RoleInfo(BaseModel):
    """角色信息"""
    role: CustomerRole
    name: str
    description: str
    core_concern: str
    communication_style: str
    decision_tendency: str
