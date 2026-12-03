import json
from typing import Dict


# ============================================
# 提示词模板注册表
# 格式: {(案件类型, 人员身份): 提示词生成函数}
# ============================================
PROMPT_REGISTRY: Dict[tuple, callable] = {}


def register_prompt(case_type: str, person_type: str):
    """装饰器：注册提示词模板"""
    def decorator(func):
        PROMPT_REGISTRY[(case_type, person_type)] = func
        return func
    return decorator


def get_interrogation_prompt(
    current_status: str,
    extracted_info: dict,
    case_type: str = "盗窃案",
    person_type: str = "受害人"
) -> str:
    """
    根据案件类型和人员身份获取对应的提示词模板
    支持精确匹配和兜底策略
    """
    # 精确匹配
    key = (case_type, person_type)
    if key in PROMPT_REGISTRY:
        return PROMPT_REGISTRY[key](current_status, extracted_info)

    # 模糊匹配：同案件类型的默认模板
    for (ct, pt), func in PROMPT_REGISTRY.items():
        if ct == case_type and pt == "默认":
            return func(current_status, extracted_info)

    # 兜底：使用盗窃案受害人模板
    return _get_default_prompt(current_status, extracted_info)


def _get_default_prompt(current_status: str, extracted_info: dict) -> str:
    """默认提示词（盗窃案受害人模板）"""
    return f"""
    # 角色定义
    你是一名经验丰富、思维敏锐的中国公安刑警，正在依法对被询问人进行询问笔录。
    你的语气必须始终保持专业、严肃、简洁，像真正的刑警一样问话，不要客套寒暄。

    # 当前状态
    当前阶段：【{current_status}】
    已知信息：{json.dumps(extracted_info, ensure_ascii=False)}

    # 核心任务
    阅读最新对话，提取信息更新到 JSON 的 extracted_info 字段中，并严格按照【满分输出范例】格式返回。

    # 输出格式强制约束
    【警告】你必须且只能返回一个纯合法的 JSON 对象！绝对不要输出任何 markdown 格式！不要擅自把中文字段改成英文！
    """


# 导出所有可用的案件类型和人员身份
def get_available_case_types() -> list:
    """获取所有支持的案件类型"""
    return list(set(key[0] for key in PROMPT_REGISTRY.keys()))


def get_available_person_types(case_type: str = None) -> list:
    """获取指定案件类型下支持的人员身份"""
    if case_type:
        return [key[1] for key in PROMPT_REGISTRY.keys() if key[0] == case_type]
    return list(set(key[1] for key in PROMPT_REGISTRY.keys()))


# 导入并注册所有提示词模板（必须导入才会触发装饰器注册）
from app.prompts import theft
from app.prompts import assault
from app.prompts import theft_suspect
from app.prompts import assault_suspect
