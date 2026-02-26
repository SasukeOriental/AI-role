"""
Prompt测试脚本
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.schemas import CustomerRole
from prompts import get_role_prompt, get_role_info, get_stage_prompt
from models.products import format_products_for_prompt


def test_role_prompts():
    """测试角色Prompt"""
    print("=" * 60)
    print("测试客户角色Prompt")
    print("=" * 60)

    for role in CustomerRole:
        info = get_role_info(role)
        print(f"\n--- {info.name} ({role.value}) ---")
        print(f"描述: {info.description[:100]}...")
        print(f"关注点: {info.core_concern}")
        print(f"沟通风格: {info.communication_style}")
        print(f"决策倾向: {info.decision_tendency}")


def test_stage_prompts():
    """测试销售阶段Prompt"""
    print("\n" + "=" * 60)
    print("测试销售阶段Prompt")
    print("=" * 60)

    from models.schemas import SalesStage
    for stage in SalesStage:
        prompt = get_stage_prompt(stage)
        print(f"\n--- {stage.value} ---")
        print(prompt[:200] + "...")


def test_product_info():
    """测试产品信息格式化"""
    print("\n" + "=" * 60)
    print("测试产品信息格式化")
    print("=" * 60)

    products = format_products_for_prompt()
    print(products[:500] + "...")


if __name__ == "__main__":
    test_role_prompts()
    test_stage_prompts()
    test_product_info()
    print("\n" + "=" * 60)
    print("Prompt测试完成！")
    print("=" * 60)
