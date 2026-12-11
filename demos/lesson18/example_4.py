"""
Lesson 18 - 示例 4：技能注册与管理
源文件: lesson18_multi_agent_tools.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_4():
    """
    示例 4：技能注册与管理

    目标：实现技能的注册、查询、启用/禁用管理
    知识点：
      - 技能注册中心
      - 技能元数据管理
      - 技能生命周期
    """
    print("\n===== 示例 4：技能注册与管理 =====")

    # 技能注册中心
    skill_registry = {}

    def register_skill(name: str, description: str, tool_func, category: str = "general"):
        """注册一个技能。"""
        skill_registry[name] = {
            "name": name,
            "description": description,
            "tool": tool_func,
            "category": category,
            "enabled": True,
        }
        print(f"[技能注册] {name} ({category})")

    def list_skills(category: str = None) -> list:
        """列出所有已注册的技能。"""
        skills = []
        for name, info in skill_registry.items():
            if category is None or info["category"] == category:
                status = "已启用" if info["enabled"] else "已禁用"
                skills.append(f"- {name}: {info['description']} [{status}]")
        return skills

    def toggle_skill(name: str, enabled: bool = True):
        """启用或禁用技能。"""
        if name in skill_registry:
            skill_registry[name]["enabled"] = enabled
            status = "已启用" if enabled else "已禁用"
            print(f"[技能状态] {name} -> {status}")
            return True
        print(f"[错误] 技能 {name} 不存在")
        return False

    def get_enabled_tools() -> list:
        """获取所有已启用的技能工具。"""
        return [info["tool"] for info in skill_registry.values() if info["enabled"]]

    # 注册技能
    @tool
    def translate_text(text: str, target_lang: str = "en") -> str:
        """翻译文本到目标语言。"""
        translations = {
            "你好_en": "Hello",
            "谢谢_en": "Thank you",
            "再见_en": "Goodbye",
        }
        key = f"{text}_{target_lang}"
        return translations.get(key, f"[翻译结果] {text}")

    @tool
    def summarize_text(text: str) -> str:
        """摘要文本内容。"""
        if len(text) > 50:
            return f"摘要: {text[:50]}..."
        return f"摘要: {text}"

    @tool
    def extract_keywords(text: str) -> str:
        """提取关键词。"""
        # 简单模拟：提取长度 > 2 的词
        words = text.split()
        keywords = [w for w in words if len(w) > 2]
        return f"关键词: {', '.join(keywords[:5])}"

    @tool
    def detect_language(text: str) -> str:
        """检测文本语言。"""
        if any("\u4e00" <= c <= "\u9fff" for c in text):
            return "检测到：中文"
        return "检测到：英文"

    # 注册到技能中心
    register_skill("translate", "翻译文本", translate_text, "language")
    register_skill("summarize", "摘要文本", summarize_text, "language")
    register_skill("keywords", "提取关键词", extract_keywords, "language")
    register_skill("detect_lang", "检测语言", detect_language, "language")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建代理（使用全部技能）
    full_agent = create_agent(
        model=model,
        tools=get_enabled_tools(),
        system_prompt="""你是一个语言处理助手，拥有翻译、摘要、关键词提取、语言检测等技能。
请根据用户需求选择合适的技能。""",
    )

    # 场景 1：查看已注册技能
    print("\n--- 场景 1：查看已注册技能 ---")
    skills = list_skills()
    print("已注册技能：")
    for s in skills:
        print(f"  {s}")

    # 场景 2：使用技能
    print("\n--- 场景 2：使用翻译技能 ---")
    print("用户: 请把 '你好' 翻译成英文")
    result2 = full_agent.invoke(
        {"messages": [("user", "请把'你好'翻译成英文")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result2['messages'][-1].content}")

    # 场景 3：禁用不需要的技能
    print("\n--- 场景 3：禁用技能 ---")
    toggle_skill("detect_lang", enabled=False)
    skills_after = list_skills()
    print("当前技能状态：")
    for s in skills_after:
        print(f"  {s}")

    # 场景 4：使用更新后的技能集
    print("\n--- 场景 4：使用更新后的技能集 ---")
    reduced_agent = create_agent(
        model=model,
        tools=get_enabled_tools(),
        system_prompt="""你是一个语言处理助手（已精简），拥有翻译、摘要、关键词提取技能。""",
    )

    print("用户: 请提取这段话的关键词：Python is a great programming language")
    result4 = reduced_agent.invoke(
        {"messages": [("user", "提取关键词：Python is a great programming language for data science")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"回复: {result4['messages'][-1].content}")

    # 重新启用技能
    toggle_skill("detect_lang", enabled=True)
    print("\n--- 技能管理总结 ---")
    print("1. 技能注册：统一注册中心管理所有技能")
    print("2. 技能查询：可按类别筛选查看")
    print("3. 技能开关：动态启用/禁用技能")
    print("4. 按需加载：根据需求组合技能集")

if __name__ == "__main__":
    example_4()
