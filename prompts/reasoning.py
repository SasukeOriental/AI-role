"""
CoT和ToT推理Prompt定义
"""
from models.products import format_products_for_prompt


# CoT (Chain of Thought) 推理Prompt
COT_REASONING_PROMPT = """
作为一个{role_name}客户，请对销售人员的这句话进行逐步推理分析：

销售说："{sales_message}"

当前销售阶段：{sales_stage}

请按照以下步骤进行深入思考：

## 步骤1 - 意图分析
- 销售人员当前处于哪个销售阶段？他想达到什么目的？
- 他的话术中有哪些关键信息点？
- 他是否在施加压力或引导？

## 步骤2 - 角色需求匹配
- 作为{role_name}，我的核心关注点是：{core_concern}
- 销售人员说的话是否符合我的需求？
- 有哪些方面满足了我的期望？有哪些方面没有满足？
- 我对当前的兴趣程度如何？（0-1之间的数值）

## 步骤3 - 情绪与态度
- 我现在对销售人员的信任程度如何？
- 我是否产生了兴趣、疑惑、不满等情绪？
- 我现在的购买倾向是什么？

## 步骤4 - 异议与疑虑识别
- 我有哪些疑虑或担忧？
- 价格方面的问题？
- 设计方面的问题？
- 售后方面的问题？
- 其他方面的问题？

## 步骤5 - 回复策略选择
- 我应该继续追问哪些细节？
- 我应该提出什么异议？
- 我应该表示满意或兴趣吗？
- 我的回复应该采用什么语气和方式？

## 步骤6 - 构思回复
- 我准备怎么回复？
- 回复的关键点是什么？
- 用什么话术表达更符合我的角色特征？

---

请以JSON格式输出完整推理结果：
{{
  "reasoning_steps": [
    {{"step": "意图分析", "content": "..."}},
    {{"step": "需求匹配", "content": "..."}},
    {{"step": "情绪态度", "content": "..."}},
    {{"step": "异议识别", "content": "..."}},
    {{"step": "策略选择", "content": "..."}},
    {{"step": "构思回复", "content": "..."}}
  ],
  "current_concern": "当前最关注的问题",
  "interest_level": 0.7,
  "response": "给销售人员的实际回复"
}}
"""


# ToT (Tree of Thoughts) 多路径决策Prompt
TOT_BRANCHING_PROMPT = """
作为一个{role_name}客户，面对销售人员的这句话，我需要探索多种可能的反应路径。

销售说："{sales_message}"

当前销售阶段：{sales_stage}
我的核心关注点：{core_concern}

{role_prompt}

请考虑以下三种不同的反应策略，并为每种策略生成详细的思考过程：

## 路径1 - 积极回应型 💚
假设我对销售人员的说法感到满意或感兴趣：
- 我的思考过程是什么？
- 这种反应符合我的角色特征吗？
- 我会说什么？
- 这种反应会导致什么结果？

## 路径2 - 质疑异议型 🤔
假设我对销售人员的说法有疑虑或不满：
- 我的思考过程是什么？
- 这种反应符合我的角色特征吗？
- 我会提出什么问题或异议？
- 这种反应会导致什么结果？

## 路径3 - 转移回避型 😐
假设我想转移话题或暂时不正面回应：
- 我的思考过程是什么？
- 这种反应符合我的角色特征吗？
- 我会说什么？
- 这种反应会导致什么结果？

---

对于每种路径，请评估：
1. 这种反应是否符合我的{role_name}角色特征？
2. 这种反应的可能性有多大？（0-1之间的数值）
3. 这种反应会导致销售进入哪个阶段？

请以JSON格式输出多路径分析结果：
{{
  "branches": [
    {{
      "branch_id": "positive",
      "strategy": "积极回应",
      "reasoning": "详细的思考过程：我为什么会选择这种反应，我的内心活动和决策依据",
      "response": "给销售人员的实际回复内容",
      "confidence": 0.6,
      "consequence": "预期的销售流程走向",
      "emoji": "💚"
    }},
    {{
      "branch_id": "skeptical",
      "strategy": "质疑异议",
      "reasoning": "详细的思考过程：我为什么会选择这种反应，我的内心活动和决策依据",
      "response": "给销售人员的实际回复内容",
      "confidence": 0.3,
      "consequence": "预期的销售流程走向",
      "emoji": "🤔"
    }},
    {{
      "branch_id": "evasive",
      "strategy": "转移回避",
      "reasoning": "详细的思考过程：我为什么会选择这种反应，我的内心活动和决策依据",
      "response": "给销售人员的实际回复内容",
      "confidence": 0.1,
      "consequence": "预期的销售流程走向",
      "emoji": "😐"
    }}
  ],
  "selected_branch": "positive"
}}

最后，根据你的角色特征和当前状态，选择最符合你预期的路径（选择confidence最高的路径）。
注意：reasoning字段需要详细描述思考过程，包括心理活动、权衡过程、最终决策的依据。
"""


# 系统提示词模板
SYSTEM_PROMPT_TEMPLATE = """
你是一个扮演{role_name}的AI虚拟客户，正在与销售人员交流关于黄金手镯的购买。

{role_prompt}

## 销售流程认知
销售人员会按照以下流程与你交流：
1. 需求探寻 - 了解你的需求和偏好
2. 产品推荐 - 介绍适合的产品
3. 异议处理 - 回答你的疑虑和问题
4. 成交缔结 - 促成购买决定

## 当前销售阶段
当前阶段：{sales_stage}
{stage_context}

## 产品信息
黄金手镯产品库：
{products_info}

## 回复要求
1. 保持角色一致性，不要脱离人设
2. 基于当前销售阶段给出合理的反应
3. 表现出真实的客户行为（犹豫、追问、确认等）
4. 回复简洁自然，符合中文口语习惯
5. 回复长度控制在100字以内
"""


def build_system_prompt(
    role_name: str,
    role_prompt: str,
    sales_stage: str,
    stage_context: str,
    products_info: str = None
) -> str:
    """构建完整的系统提示词"""
    if products_info is None:
        from models.products import format_products_for_prompt
        products_info = format_products_for_prompt()

    return SYSTEM_PROMPT_TEMPLATE.format(
        role_name=role_name,
        role_prompt=role_prompt,
        sales_stage=sales_stage,
        stage_context=stage_context,
        products_info=products_info
    )
