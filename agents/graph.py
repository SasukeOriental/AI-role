"""
LangGraph状态机定义
"""
from typing import TypedDict, Annotated, Literal
from operator import add
from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic
import json


# 定义状态结构
class AgentState(TypedDict):
    """智能体状态"""
    messages: Annotated[list, add]
    session_id: str
    customer_role: str
    sales_stage: str
    sales_message: str
    reasoning_result: dict
    tot_result: dict
    final_response: str
    should_continue: bool


def create_customer_graph(model_name: str = "glm-4.5-air", api_key: str = "",
                          base_url:str = ""):
    """创建客户智能体图"""

    # 创建LLM
    llm = ChatAnthropic(
        model=model_name,
        anthropic_api_key=api_key,
        base_url=base_url,
        temperature=0.7,
        max_tokens=1000
    )

    # 定义状态图
    graph = StateGraph(AgentState)

    # 添加节点
    graph.add_node("analyze_input", analyze_input_node(llm))
    graph.add_node("reason", reasoning_node(llm))
    graph.add_node("tot_branching", tot_branching_node(llm))
    graph.add_node("generate_response", response_node(llm))
    graph.add_node("update_stage", update_stage_node)

    # 添加边 - 线性流程（CoT -> ToT -> Response）
    graph.set_entry_point("analyze_input")
    graph.add_edge("analyze_input", "reason")
    graph.add_edge("reason", "tot_branching")
    graph.add_edge("tot_branching", "generate_response")
    graph.add_edge("generate_response", "update_stage")

    # 条件边 - 决定是否继续
    graph.add_conditional_edges(
        "update_stage",
        check_should_continue,
        {
            "continue": END,
            "end": END
        }
    )

    return graph.compile()


def analyze_input_node(llm):
    """分析输入节点"""
    def node_func(state: AgentState):
        from prompts.sales_stages import STAGE_DETECTION_PROMPT

        prompt = STAGE_DETECTION_PROMPT.format(message=state["sales_message"])

        response = llm.invoke([{"role": "user", "content": prompt}])
        detected_stage = response.content.strip()

        # 验证阶段是否有效
        valid_stages = ["greeting", "need_discovery", "product_recommendation",
                       "objection_handling", "closing"]
        if detected_stage not in valid_stages:
            detected_stage = "need_discovery"

        state["sales_stage"] = detected_stage
        return state
    return node_func


def tot_branching_node(llm):
    """ToT多分支决策节点 - 在关键决策点触发"""
    def node_func(state: AgentState):
        from prompts.customer_roles import get_role_prompt, get_role_info
        from models.schemas import CustomerRole
        from prompts.reasoning import TOT_BRANCHING_PROMPT

        role = CustomerRole(state["customer_role"])
        role_info = get_role_info(role)

        # 判断是否为关键决策点（产品推荐、异议处理、成交缔结阶段触发ToT）
        critical_stages = ["product_recommendation", "objection_handling", "closing"]
        is_critical = state["sales_stage"] in critical_stages

        if not is_critical:
            # 非关键决策点，不执行ToT
            state["tot_result"] = {
                "enabled": False,
                "branches": [],
                "selected_branch": None
            }
            return state

        prompt = TOT_BRANCHING_PROMPT.format(
            role_name=role_info.name,
            sales_message=state["sales_message"],
            sales_stage=state["sales_stage"],
            core_concern=role_info.core_concern,
            role_prompt=get_role_prompt(role)
        )

        response = llm.invoke([{"role": "user", "content": prompt}])

        try:
            content = response.content.strip()
            # 处理可能的markdown代码块
            import re
            if "```json" in content:
                json_match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)
                if json_match:
                    content = json_match.group(1)
            elif "```" in content:
                json_match = re.search(r'```\s*(.*?)\s*```', content, re.DOTALL)
                if json_match:
                    content = json_match.group(1)

            result = json.loads(content)
            result["enabled"] = True
            state["tot_result"] = result
        except Exception as e:
            print(f"ToT JSON解析失败: {e}")
            print(f"原始响应: {response.content}")
            state["tot_result"] = {
                "enabled": True,
                "branches": [],
                "selected_branch": None
            }

        return state
    return node_func


def reasoning_node(llm):
    """CoT推理节点"""
    def node_func(state: AgentState):
        from prompts.customer_roles import get_role_prompt, get_role_info
        from models.schemas import CustomerRole
        from models.products import format_products_for_prompt
        from agents.memory import memory

        role = CustomerRole(state["customer_role"])
        role_info = get_role_info(role)

        # 获取历史对话摘要（记忆压缩）
        conversation_summary = ""
        session = memory.get_session(state["session_id"])
        if session and len(session.messages) > 2:  # 超过2轮对话才添加摘要
            recent_messages = session.messages[-4:]  # 只取最近4条消息作为摘要
            summary_parts = []
            for msg in recent_messages:
                role_name = "销售" if msg.role == "user" else "我（客户）"
                summary_parts.append(f"{role_name}: {msg.content}")
            conversation_summary = f"""
## 历史对话摘要（最近{len(recent_messages)}轮）
{chr(10).join(summary_parts)}

"""

        prompt = f"""
作为一个{role_info.name}客户，请对销售人员的这句话进行逐步推理分析：

{conversation_summary}
销售说："{state['sales_message']}"

当前销售阶段：{state['sales_stage']}

{get_role_prompt(role)}

请按照以下步骤思考：
1. 意图分析 - 销售人员的目的
2. 需求匹配 - 是否符合我的{role_info.name}特征
3. 异议识别 - 我有什么疑虑（注意：不要重复问销售人员已经回答过的问题）
4. 策略选择 - 我该如何回复
5. 构思回复 - 回复内容

请以JSON格式输出：
{{
  "thought_process": "完整的思考过程",
  "current_concern": "当前关注点",
  "interest_level": 0.5,
  "response": "给销售人员的回复"
}}
"""

        response = llm.invoke([{"role": "user", "content": prompt}])

        try:
            content = response.content.strip()
            # 先处理可能的markdown代码块
            import re
            if "```json" in content:
                json_match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)
                if json_match:
                    content = json_match.group(1)
            elif "```" in content:
                # 处理没有语言标记的代码块
                json_match = re.search(r'```\s*(.*?)\s*```', content, re.DOTALL)
                if json_match:
                    content = json_match.group(1)

            # 解析JSON
            result = json.loads(content)
            state["reasoning_result"] = result
        except Exception as e:
            # 打印错误以便调试
            print(f"JSON解析失败: {e}")
            print(f"原始响应: {response.content}")
            state["reasoning_result"] = {
                "thought_process": "分析销售人员的意图和我的需求",
                "current_concern": "了解产品信息",
                "interest_level": 0.5,
                "response": "嗯，好的。"
            }

        return state
    return node_func


def response_node(llm):
    """生成响应节点"""
    def node_func(state: AgentState):
        from prompts.customer_roles import get_role_prompt
        from models.schemas import CustomerRole
        from models.products import format_products_for_prompt
        from agents.memory import memory

        role = CustomerRole(state["customer_role"])
        role_prompt = get_role_prompt(role)
        products_info = format_products_for_prompt()

        # 获取历史对话（记忆压缩：只取最近6条）
        conversation_context = ""
        if state.get("messages"):
            recent_messages = state["messages"][-6:]  # 最近6条消息
            if recent_messages:
                context_parts = []
                for msg in recent_messages:
                    role_name = "销售" if msg["role"] == "user" else "我（客户）"
                    context_parts.append(f"{role_name}: {msg['content']}")
                conversation_context = f"""
## 最近的对话
{chr(10).join(context_parts)}

"""

        system_prompt = f"""
你是一个扮演AI虚拟客户，正在与销售人员交流关于黄金手镯的购买。

{role_prompt}

{conversation_context}
## 当前销售阶段
当前阶段：{state['sales_stage']}

## 产品信息
{products_info}

## 回复要求
1. 保持角色一致性，不要脱离人设
2. 基于当前销售阶段给出合理的反应
3. 表现出真实的客户行为（犹豫、追问、确认等）
4. 回复自然丰富，符合中文口语习惯
5. 回复长度控制在100-200字之间，要有一定的对话内容
6. 重要：注意历史对话，不要重复问销售人员已经回答过的问题（如分期付款等）
"""

        user_prompt = f"""
销售人员说："{state['sales_message']}"

请以{state['customer_role']}客户的身份回复。
"""

        response = llm.invoke([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ])

        # 如果有推理结果，使用推理中的response
        if state.get("reasoning_result") and state["reasoning_result"].get("response"):
            state["final_response"] = state["reasoning_result"]["response"]
        else:
            state["final_response"] = response.content.strip()

        return state
    return node_func


def update_stage_node(state: AgentState):
    """更新状态节点"""
    # 记录推理步骤到记忆
    from agents.memory import memory
    from models.schemas import ReasoningStep, DecisionBranch

    reasoning = state.get("reasoning_result", {})
    tot_result = state.get("tot_result", {})

    # 清除旧的ToT分支（每次新对话前清除）
    memory.clear_old_tot_branches(state["session_id"])

    if reasoning:
        # 添加推理步骤
        memory.add_reasoning_step(
            session_id=state["session_id"],
            step_number=len(memory.get_session(state["session_id"]).reasoning_chain) + 1,
            step_name="客户思考",
            reasoning=reasoning.get("thought_process", ""),
            conclusion=reasoning.get("response", "")
        )

        # 更新客户内心状态
        memory.update_customer_mind(
            state["session_id"],
            current_concern=reasoning.get("current_concern"),
            interest_level=reasoning.get("interest_level", 0.5)
        )

    # 保存ToT分支到记忆
    if tot_result.get("enabled", False) and tot_result.get("branches"):
        for branch_data in tot_result["branches"]:
            branch = DecisionBranch(
                branch_id=branch_data.get("branch_id", ""),
                strategy=branch_data.get("strategy", ""),
                reasoning=branch_data.get("reasoning", ""),
                response=branch_data.get("response", ""),
                confidence=branch_data.get("confidence", 0.0)
            )
            memory.add_tot_branch(state["session_id"], branch)

    # 添加对话消息
    memory.add_message(state["session_id"], "user", state["sales_message"])
    memory.add_message(state["session_id"], "assistant", state["final_response"])

    # 更新销售阶段
    memory.update_stage(state["session_id"], state["sales_stage"])

    return state


def check_should_continue(state: AgentState) -> Literal["continue", "end"]:
    """检查是否应该继续对话"""
    state["should_continue"] = True
    return "continue"
