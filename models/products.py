"""
黄金手镯产品数据
"""
from typing import List, Dict


# 黄金手镯产品库
PRODUCTS = {
    "classic_simple": {
        "id": "classic_simple",
        "name": "经典光面圆镯",
        "price": 8800,
        "weight": "15.6g",
        "material": "足金999",
        "design": "简约光面设计，经典百搭",
        "features": [
            "999足金保证",
            "传统光面工艺",
            "可调节开口设计",
            "附有国检证书"
        ],
        "suitable_for": ["预算敏感型", "日常佩戴"],
        "tags": ["性价比高", "经典款", "保值"]
    },
    "craft_flower": {
        "id": "craft_flower",
        "name": "非遗古法花丝镯",
        "price": 15800,
        "weight": "18.2g",
        "material": "足金999",
        "design": "传统古法工艺，花丝编织纹理",
        "features": [
            "非遗古法手工制作",
            "花丝编织工艺",
            "哑光质感复古",
            "大师监制"
        ],
        "suitable_for": ["追求独特设计型", "收藏价值"],
        "tags": ["独特设计", "非遗工艺", "收藏价值"]
    },
    "modern_twist": {
        "id": "modern_twist",
        "name": "时尚扭纹开口镯",
        "price": 12800,
        "weight": "16.8g",
        "material": "足金999",
        "design": "现代扭纹造型，简约时尚",
        "features": [
            "扭纹立体设计",
            "开口方便佩戴",
            "时尚百搭款式",
            "支持个性刻字"
        ],
        "suitable_for": ["追求独特设计型", "现代审美"],
        "tags": ["时尚设计", "立体造型", "可刻字"]
    },
    "budget_friendly": {
        "id": "budget_friendly",
        "name": "入门款轻量手镯",
        "price": 5800,
        "weight": "10.5g",
        "material": "足金999",
        "design": "轻量化设计，适合初次购买",
        "features": [
            "入门级价格",
            "轻便舒适",
            "基础光面工艺",
            "七天无理由退货"
        ],
        "suitable_for": ["预算敏感型", "初次购买"],
        "tags": ["价格实惠", "轻量设计", "无理由退货"]
    },
    "luxury_diamond": {
        "id": "luxury_diamond",
        "name": "钻石镶嵌豪华镯",
        "price": 28800,
        "weight": "22.5g",
        "material": "足金999",
        "design": "黄金镶嵌天然钻石，奢华大气",
        "features": [
            "天然真钻镶嵌",
            "豪华设计",
            "限量发售",
            "终身免费保养"
        ],
        "suitable_for": ["追求独特设计型", "高端客户"],
        "tags": ["奢华", "限量", "真钻镶嵌"]
    }
}


def get_product(product_id: str) -> Dict:
    """获取指定产品"""
    return PRODUCTS.get(product_id, {})


def get_all_products() -> Dict:
    """获取所有产品"""
    return PRODUCTS


def format_products_for_prompt() -> str:
    """将产品格式化为Prompt字符串"""
    result = []
    for pid, product in PRODUCTS.items():
        result.append(f"""
产品: {product['name']} (ID: {pid})
价格: ¥{product['price']} ({product['weight']})
设计特色: {product['design']}
主要特点: {'、'.join(product['features'])}
标签: {'、'.join(product['tags'])}
""")
    return "\n".join(result)
