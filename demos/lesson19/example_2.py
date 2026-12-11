"""
Lesson 19 - 示例 2：复杂业务逻辑实现
源文件: lesson19_multi_agent_workflow.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_2():
    """
    示例 2：复杂业务逻辑实现

    目标：实现多步骤、多条件的复杂业务流程
    知识点：
      - 状态机模式在工作流中的应用
      - 多阶段处理管道
      - 异常处理与回滚机制
    """
    print("\n===== 示例 2：复杂业务逻辑实现 =====")

    # 模拟员工入职流程数据
    employees = [
        {"id": "EMP001", "name": "张三", "department": "技术部", "level": "P7", "remote": False},
        {"id": "EMP002", "name": "李四", "department": "市场部", "level": "P5", "remote": True},
        {"id": "EMP003", "name": "王五", "department": "技术部", "level": "P9", "remote": False},
    ]

    # 工作流状态追踪
    workflow_states = {}

    # ---- 工具定义 ----
    @tool
    def check_equipment(employee_id: str) -> str:
        """检查并分配办公设备。"""
        emp = next((e for e in employees if e["id"] == employee_id), None)
        if not emp:
            return "员工不存在"

        equipment = ["笔记本电脑", "显示器", "键鼠套装"]
        if emp["level"] in ["P8", "P9"]:
            equipment.append("额外显示器")

        if emp["remote"]:
            equipment = ["远程办公设备包", "VPN 账号"]

        return f"已为 {emp['name']} 分配设备: {', '.join(equipment)}"

    @tool
    def setup_accounts(employee_id: str) -> str:
        """创建系统账号。"""
        emp = next((e for e in employees if e["id"] == employee_id), None)
        if not emp:
            return "员工不存在"

        accounts = [f"企业邮箱: {emp['name']}@company.com", "内部通讯工具账号"]
        if emp["department"] == "技术部":
            accounts.extend(["Git 仓库权限", "服务器 SSH 权限", "云控制台权限"])

        return f"已为 {emp['name']} 创建账号:\n" + "\n".join(f"  - {a}" for a in accounts)

    @tool
    def schedule_training(employee_id: str) -> str:
        """安排入职培训。"""
        emp = next((e for e in employees if e["id"] == employee_id), None)
        if not emp:
            return "员工不存在"

        training = ["公司介绍", "规章制度"]
        if emp["level"] in ["P7", "P8", "P9"]:
            training.append("管理层培训")
        if emp["remote"]:
            training.append("远程协作规范")

        return f"已为 {emp['name']} 安排培训: {', '.join(training)}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[check_equipment, setup_accounts, schedule_training],
        system_prompt="""你是一个入职流程协调助手。
根据员工的部门和级别，调用相应的工具完成入职准备。
最后生成一份完整的入职报告。""",
    )

    # ---- 多阶段工作流 ----
    for emp in employees:
        print(f"\n{'='*50}")
        print(f"处理员工入职: {emp['name']} ({emp['department']}, {emp['level']})")
        print(f"{'='*50}")

        workflow_states[emp["id"]] = {"steps_completed": [], "errors": []}

        try:
            # 阶段 1：设备分配
            print("\n[阶段 1] 设备分配...")
            result1 = agent.invoke(
                {"messages": [("user", f"请为员工 {emp['id']} 检查并分配办公设备")]},
                config={"callbacks": [langfuse_handler]},
            )
            print(f"  {result1['messages'][-1].content}...")
            workflow_states[emp["id"]]["steps_completed"].append("equipment")

            # 阶段 2：账号创建
            print("\n[阶段 2] 账号创建...")
            result2 = agent.invoke(
                {"messages": [("user", f"请为员工 {emp['id']} 创建系统账号")]}, config={"callbacks": [langfuse_handler]}
            )
            print(f"  {result2['messages'][-1].content}...")
            workflow_states[emp["id"]]["steps_completed"].append("accounts")

            # 阶段 3：培训安排
            print("\n[阶段 3] 培训安排...")
            result3 = agent.invoke(
                {"messages": [("user", f"请为员工 {emp['id']} 安排入职培训")]}, config={"callbacks": [langfuse_handler]}
            )
            print(f"  {result3['messages'][-1].content}...")
            workflow_states[emp["id"]]["steps_completed"].append("training")

            print(f"\n[完成] {emp['name']} 入职流程全部完成！")

        except Exception as e:
            print(f"\n[错误] {emp['name']} 入职流程出错: {e}")
            workflow_states[emp["id"]]["errors"].append(str(e))

    # 汇总报告
    print(f"\n{'='*50}")
    print("入职流程汇总报告:")
    for emp_id, state in workflow_states.items():
        emp = next(e for e in employees if e["id"] == emp_id)
        print(f"  {emp['name']}: 完成 {len(state['steps_completed'])}/3 步, 错误 {len(state['errors'])} 个")

if __name__ == "__main__":
    example_2()
