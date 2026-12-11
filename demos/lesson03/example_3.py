"""
Lesson 03 - 示例 3：运行时上下文访问（ToolRuntime）
源文件: lesson03_tools_advanced.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import warnings
import logging
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
warnings.filterwarnings("ignore", message=".*Pydantic serializer.*")
warnings.filterwarnings("ignore", message=".*Pre-structured output.*")
logging.getLogger("pydantic").setLevel(logging.ERROR)
from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from pydantic import BaseModel, Field
from typing import Literal
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：运行时上下文访问（ToolRuntime）

    目标：掌握工具如何访问运行时信息
    知识点：
      - ToolRuntime 的使用
      - 访问对话历史（state）
      - 访问用户上下文（context）
      - 流式写入（stream_writer）
    """
    print("\n===== 示例 3：运行时上下文访问 =====")

    # 过滤 Pydantic 序列化警告（LangGraph checkpointing 的已知行为）
    import warnings

    warnings.filterwarnings("ignore", message="Pydantic serializer warnings")

    # 定义用户上下文
    class UserContext(BaseModel):
        """用户上下文信息。"""

        user_id: str
        user_name: str

    # 工具 1：访问对话历史
    @tool
    def get_conversation_history(runtime: ToolRuntime) -> str:
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：runtime: ToolRuntime 自动注入
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # ToolRuntime 是 LangChain 在执行工具函数时自动注入的"运行时上下文"对象。
        #
        # 关键特性：
        #   - 工具函数中声明 runtime: ToolRuntime 参数时，LangChain 会**自动注入**
        #   - 这个参数**不会**暴露给 AI，AI 看不到也调不了
        #   - 它不是工具函数的业务参数，而是框架注入的元数据
        #
        # 常用属性：
        #   runtime.context       → 用户自定义上下文（通过 invoke 的 context= 传入）
        #   runtime.state         → AgentState（Agent 的完整状态）
        #   runtime.stream_writer → 流式写入函数
        #
        # 自动注入的原理：
        #   LangChain 在工具调用时，会检查函数签名中是否有 runtime: ToolRuntime 参数，
        #   如果有，就自动传入 ToolRuntime 实例。这是框架的"魔法"行为，不需要手动处理。
        #
        # 示例：
        #   @tool
        #   def my_tool(param1: str, runtime: ToolRuntime) -> str:
        #       # runtime 是自动注入的，不需要调用方传入
        #       messages = runtime.state["messages"]
        #       return f"结果: {param1}"
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """
        获取当前对话历史。

        这个工具可以查看之前的对话内容。
        runtime 参数是自动注入的，不会暴露给 AI。
        """
        messages = runtime.state["messages"]
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：runtime.state["messages"]
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # runtime.state 是 AgentState 类型（本质是一个字典），
        # 包含 Agent 的完整运行时状态。
        #
        # state["messages"] 存储了完整的对话历史，
        # 包括用户消息、AI 回复、工具调用结果等。
        #
        # 每个消息对象具有：
        #   msg.type    → 消息类型（"human", "ai", "tool" 等）
        #   msg.content → 消息内容
        #
        # 示例用法：
        #   messages = runtime.state["messages"]
        #   for msg in messages:
        #       if msg.type == "human":
        #           print(msg.content)
        #
        # 注意：state 中还可能包含 checkpoints、metadata 等其他字段，
        # 但 messages 是最常用的。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        # 提取最近的 3 条用户消息
        user_messages = []
        for msg in reversed(messages):
            if hasattr(msg, "type") and msg.type == "human":
                user_messages.append(msg.content)
                if len(user_messages) >= 3:
                    break

        if user_messages:
            return "最近的用户消息:\n" + "\n".join(f"- {msg}" for msg in reversed(user_messages))
        return "暂无历史消息"

    # 工具 2：访问用户上下文
    @tool
    def get_user_profile(runtime: ToolRuntime[UserContext]) -> str:
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：ToolRuntime[UserContext] 泛型类型
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # ToolRuntime 支持泛型参数，用于指定上下文的类型。
        #
        # ToolRuntime[UserContext] 表示：
        #   - runtime.context 的类型是 UserContext
        #   - 获得完整的 IDE 类型检查和自动补全
        #
        # 使用方式：
        #   class UserContext(BaseModel):
        #       user_id: str
        #       user_name: str
        #
        #   @tool
        #   def my_tool(runtime: ToolRuntime[UserContext]) -> str:
        #       user_id = runtime.context.user_id   # IDE 有提示
        #       name = runtime.context.user_name     # 类型安全
        #
        # 不指定泛型参数时（ToolRuntime 不加 [ ]），
        # runtime.context 的类型是 Any，没有类型检查。
        #
        # 建议始终使用 ToolRuntime[YourContextClass] 获得类型安全。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """
        获取当前模型的个人信息。

        通过 runtime.context 访问用户上下文。
        """
        user_id = runtime.context.user_id
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：runtime.context
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # runtime.context 用于访问通过 agent.invoke() 的 context= 参数
        # 传入的用户自定义上下文数据。
        #
        # 数据流向：
        #   1. 定义上下文类：class UserContext(BaseModel): ...
        #   2. 创建 Agent 时声明：context_schema=UserContext
        #   3. 调用时传入数据：agent.invoke(..., context=UserContext(...))
        #   4. 工具中访问：runtime.context.user_id
        #
        # 注意：
        #   - 如果调用时没有传入 context=，runtime.context 为 None
        #   - 如果创建 Agent 时没有声明 context_schema，runtime.context 也为 None
        #   - 建议始终声明 context_schema，获得类型安全和 IDE 提示
        #
        # 与 middleware 的关系：
        #   runtime.context 不仅在工具中可以访问，在中间件（middleware）
        #   中同样可以使用，实现全局上下文共享。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        user_name = runtime.context.user_name

        # 模拟用户数据库
        user_db = {
            "001": {"name": "张三", "level": "VIP", "points": 5000},
            "002": {"name": "李四", "level": "普通会员", "points": 1200},
            "003": {"name": "王五", "level": "黄金会员", "points": 8000},
        }

        user = user_db.get(user_id, {})
        if user:
            return (
                f"用户信息:\n"
                f"  - 姓名: {user.get('name', user_name)}\n"
                f"  - 等级: {user.get('level', '未知')}\n"
                f"  - 积分: {user.get('points', 0)}"
            )
        return f"未找到用户 {user_id} 的信息"

    # 工具 3：流式写入进度
    @tool
    def generate_report(topic: str, runtime: ToolRuntime) -> str:
        """
        生成主题报告。

        使用 stream_writer 实时显示进度。
        """
        writer = runtime.stream_writer
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：runtime.stream_writer
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # runtime.stream_writer 是一个可调用对象（Callable[[str], None]），
        # 用于在工具执行过程中实时输出进度信息。
        #
        # 使用场景：
        #   - 长时间运行的任务（如报告生成、数据分析）
        #   - 需要向用户或开发者展示执行进度
        #   - 流式响应场景中提供中间状态反馈
        #
        # 示例：
        #   writer = runtime.stream_writer
        #   writer("正在收集资料...")
        #   writer("正在分析数据...")
        #   writer("报告生成完成！")
        #
        # 输出会在 agent.stream() 的 "updates" 模式中捕获，
        # 配合 stream_mode="updates" 使用效果最佳。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 模拟报告生成过程
        writer(f"开始生成 '{topic}' 报告...")
        writer("正在收集资料...")
        writer("正在分析数据...")
        writer("正在撰写报告...")
        writer("报告生成完成！")

        return f"关于 '{topic}' 的报告已生成。"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建 Agent
    agent = create_agent(
        model=model,
        tools=[get_conversation_history, get_user_profile, generate_report],
        system_prompt="""你是一个智能助手，可以：
- 查看对话历史
- 获取用户信息
- 生成报告

根据用户需求选择合适的工具。""",
        context_schema=UserContext,
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：context_schema=UserContext 在 create_agent 中
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # context_schema 在创建 Agent 时声明上下文的类型。
        #
        # 作用：
        #   1. 告诉 LangChain 后续会通过 context= 传入什么类型的数据
        #   2. 使 runtime.context 获得确定的类型（而非 None）
        #   3. 启用 IDE 类型检查和自动补全
        #
        # 配对使用流程：
        #   context_schema=UserContext   ← 创建时声明类型（这里）
        #         ↓
        #   agent.invoke(..., context=UserContext(...))  ← 调用时传入数据
        #         ↓
        #   runtime.context.user_id       ← 工具/中间件中访问
        #
        # 注意：
        #   - context_schema 是可选的，不声明时 runtime.context 为 None
        #   - 建议始终声明 context_schema，获得类型安全
        #   - 类型可以是 dataclass、BaseModel 或任意 Python 类
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    )

    # 测试 1：获取用户信息
    # print("\n--- 测试 1：获取用户信息 ---")
    # result1 = agent.invoke(
    #     {"messages": [("user", "我的个人信息是什么？")]},
    #     config={"callbacks": [langfuse_handler]},
    #     context=UserContext(user_id="001", user_name="张三"),
    # )
    # # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # # 代码解释：context=UserContext(...) 在 agent.invoke() 中
    # # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # # context 参数在调用 agent.invoke() 时传入具体的上下文数据。

    # # 与 context_schema 的关系：
    # #   context_schema=UserContext   ← 声明类型（create_agent 时）
    # #   context=UserContext(...)     ← 传入数据（invoke 时）

    # # 每次 invoke 都可以传入不同的 context，实现：
    # #   - 多用户隔离（不同用户有不同的 user_id）
    # #   - 动态上下文（同一次会话中可以切换上下文）
    # #   - 租户隔离（SaaS 场景中区分不同租户）

    # # 示例：
    # # agent.invoke(
    # #       {"messages": [("user", "我的信息是什么？")]},
    # #       context=UserContext(user_id="001", user_name="张三"),
    # # )

    # # context 是可选的，不传入时 runtime.context 为 None。
    # # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # print(f"AI: {result1['messages'][-1].content}")
    # return
    # 测试 2：生成报告
    print("\n--- 测试 2：生成报告 ---")
    for chunk in agent.stream(
        {"messages": [("user", "帮我生成一份关于 AI 发展的报告")]},
        config={"callbacks": [langfuse_handler]},
        context=UserContext(user_id="001", user_name="张三"),
        stream_mode=["messages","custom"],
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：stream_mode="updates"
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # stream_mode 控制 agent.stream() 返回的数据格式。
        #
        # "updates" 模式：
        #   - 只返回每个节点的增量更新（而不是完整状态）
        #   - 返回格式：{"节点名": {"字段": 值}}
        #   - 适合：实时监控工具执行进度、中间结果
        #
        # 其他可选模式：
        #   "values"    → 返回完整的 AgentState（数据量大）
        #   "messages"  → 只返回消息更新
        #   "custom"    → 自定义流式输出
        #
        # 与 stream_writer 的配合：
        #   工具中使用 runtime.stream_writer("进度信息")
        #   输出会在 stream_mode="updates" 的 chunk 中捕获
        #
        # 示例：
        #   for chunk in agent.stream(..., stream_mode="updates"):
        #       print(chunk)
        #       # 输出如：{"generate_report": {"messages": [...]}}
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        version="v2",
    ):
        print(f"AI: {chunk}")

if __name__ == "__main__":
    example_3()
