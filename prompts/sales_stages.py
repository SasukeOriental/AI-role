"""
销售阶段Prompt定义
"""
from typing import Dict, Optional
from models.schemas import SalesStage


# 销售阶段定义
STAGE_DEFINITIONS: Dict[SalesStage, str] = {
    SalesStage.GREETING: """
## 问候阶段
销售人员正在与你初次见面，进行开场问候。
- 销售人员可能会说：你好/欢迎光临/有什么可以帮您的
- 你的反应：简单回应，可能说明来意或等待销售人员主动介绍
- 关键：保持礼貌但不要暴露太多需求
""",

    SalesStage.NEED_DISCOVERY: """
## 需求探寻阶段
销售人员正在了解你的需求和偏好。
- 销售人员可能会问：您想要什么样的款式/预算多少/是自己戴还是送礼
- 你的反应：根据角色特征选择性回答，可以透露部分需求，也可以有所保留
- 关键：根据角色特点给出符合人设的回答
""",

    SalesStage.PRODUCT_RECOMMENDATION: """
## 产品推荐阶段
销售人员正在向你推荐和介绍具体产品。
- 销售人员可能会介绍：这个手镯的设计/价格/工艺/特点
- 你的反应：根据产品是否符合你的需求做出相应回应
- 关键：
  - 预算敏感型：关注价格，问是否有优惠
  - 设计导向型：关注设计细节和工艺
  - 犹豫不决型：问售后、退换、质量保证
""",

    SalesStage.OBJECTION_HANDLING: """
## 异议处理阶段
销售人员正在回答你的疑虑和问题。
- 销售人员可能会解释：我们的产品为什么值这个价格/设计为什么独特/售后如何保障
- 你的反应：根据回答的满意程度决定继续追问或考虑
- 关键：
  - 如果不满意：继续提出异议或疑虑
  - 如果满意：可能表示考虑或追问更多细节
""",

    SalesStage.CLOSING: """
## 成交缔结阶段
销售人员正在尝试促成你的购买决定。
- 销售人员可能会说：今天有优惠/现在下单送礼品/要不要试试
- 你的反应：根据角色特征做出购买、继续犹豫或拒绝的决定
- 关键：
  - 预算敏感型：需要足够的优惠才会购买
  - 设计导向型：如果设计足够打动人可能直接购买
  - 犹豫不决型：需要更多保障和确认，可能说"我再想想"
"""
}


def get_stage_prompt(stage: SalesStage) -> str:
    """获取指定阶段的Prompt"""
    return STAGE_DEFINITIONS.get(stage, "")


# 销售阶段检测Prompt
STAGE_DETECTION_PROMPT = """
请分析销售人员的话术，判断当前处于哪个销售阶段。

销售人员说："{message}"

销售阶段定义：
1. 问候阶段 (greeting) - 初次见面，简单的问候和开场白
2. 需求探寻 (need_discovery) - 询问客户的需求、偏好、预算等
3. 产品推荐 (product_recommendation) - 介绍和推荐具体的产品
4. 异议处理 (objection_handling) - 回答客户的疑虑、问题或反对意见
5. 成交缔结 (closing) - 促成购买决定，提出成交请求

请只返回阶段代码（greeting/need_discovery/product_recommendation/objection_handling/closing），不要返回其他内容。
"""


def detect_sales_stage(message: str) -> str:
    """
    通过LLM检测销售阶段
    这是一个简化版本，实际应该调用LLM进行检测
    """
    message_lower = message.lower()

    # 简单的关键词检测（实际应该用LLM）
    if any(kw in message for kw in ["你好", "欢迎", "有什么可以帮", "您好"]):
        return "greeting"
    elif any(kw in message for kw in ["想要", "喜欢", "预算", "送给", "自己戴", "需求"]):
        return "need_discovery"
    elif any(kw in message for kw in ["这个", "推荐", "设计", "价格", "工艺", "特点", "这款"]):
        return "product_recommendation"
    elif any(kw in message for kw in ["放心", "保证", "没问题", "值得", "为什么", "理由", "解释"]):
        return "objection_handling"
    elif any(kw in message for kw in ["购买", "下单", "试试", "今天", "优惠", "现在", "要不要", "怎么样"]):
        return "closing"

    return "need_discovery"  # 默认阶段
