"""
Lesson 26 - 示例 5：部署策略
源文件: lesson26_langfuse_observability_testing.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os
import asyncio
load_dotenv()
model = init_chat_model("glm-5", model_provider="openai", temperature=0.3)

def example_5():
    """
    示例 5：部署策略

    目标：了解不同的 Agent 部署模式与策略
    知识点：
      - 本地部署
      - 云端部署
      - 混合部署
      - 部署模式对比
      - 灰度发布
    """
    print("\n===== 示例 5：部署策略 =====")

    # ---- 部署策略模拟器 ----
    class DeploymentStrategySimulator:
        """模拟不同部署策略的特点与成本。"""

        def __init__(self):
            self.strategies = {
                "local": {
                    "name": "本地部署",
                    "description": "在自有服务器上运行 Agent",
                    "pros": ["数据完全可控", "无网络延迟", "成本可预测", "自定义程度高"],
                    "cons": ["需要运维团队", "硬件成本高", "扩展性有限", "需要自行备份"],
                    "cost_model": "固定成本 + 运维人力",
                    "suitable_for": "数据敏感型应用、内部工具",
                    "setup_complexity": 4,  # 1-5
                    "scalability": 2,
                    "data_security": 5,
                },
                "cloud": {
                    "name": "云端部署",
                    "description": "使用云服务商（AWS/GCP/阿里云）部署",
                    "pros": ["弹性扩展", "无需运维", "全球可用", "内置监控"],
                    "cons": ["数据在第三方", "成本波动", "网络依赖", "供应商锁定"],
                    "cost_model": "按使用量付费",
                    "suitable_for": "面向公众的应用、快速迭代产品",
                    "setup_complexity": 2,
                    "scalability": 5,
                    "data_security": 3,
                },
                "hybrid": {
                    "name": "混合部署",
                    "description": "敏感数据本地处理，其他功能云端运行",
                    "pros": ["兼顾安全与扩展", "灵活配置", "风险分散", "最优性价比"],
                    "cons": ["架构复杂", "需要协调", "调试困难", "运维挑战"],
                    "cost_model": "混合模式",
                    "suitable_for": "企业级应用、合规要求高的场景",
                    "setup_complexity": 5,
                    "scalability": 4,
                    "data_security": 4,
                },
                "serverless": {
                    "name": "无服务器部署",
                    "description": "使用 Serverless 函数运行 Agent 逻辑",
                    "pros": ["零运维", "自动扩展", "按调用付费", "快速部署"],
                    "cons": ["冷启动延迟", "执行时间限制", "调试困难", "供应商锁定"],
                    "cost_model": "按调用次数和时长付费",
                    "suitable_for": "事件驱动场景、间歇性负载",
                    "setup_complexity": 2,
                    "scalability": 5,
                    "data_security": 3,
                },
            }

        def compare_strategies(self) -> str:
            """对比所有部署策略。"""
            result = "部署策略对比:\n"
            result += "=" * 80 + "\n"
            result += f"{'策略':<12} {'设置难度':<10} {'扩展性':<10} {'安全性':<10} {'适用场景'}\n"
            result += "-" * 80 + "\n"
            for key, strat in self.strategies.items():
                bars = lambda n: "█" * n + "░" * (5 - n)
                result += (
                    f"{strat['name']:<10} "
                    f"{bars(strat['setup_complexity'])}({strat['setup_complexity']})  "
                    f"{bars(strat['scalability'])}({strat['scalability']})  "
                    f"{bars(strat['data_security'])}({strat['data_security']})  "
                    f"{strat['suitable_for']}\n"
                )
            return result

        def get_recommendation(self, requirements: dict) -> str:
            """根据需求推荐部署策略。"""
            scores = {}
            for key, strat in self.strategies.items():
                score = 0
                if requirements.get("high_security"):
                    score += strat["data_security"] * 2
                if requirements.get("high_scalability"):
                    score += strat["scalability"] * 2
                if requirements.get("low_complexity"):
                    score += (6 - strat["setup_complexity"]) * 1.5
                if requirements.get("cost_predictable"):
                    if "固定" in strat["cost_model"]:
                        score += 3
                scores[key] = score

            best = max(scores, key=scores.get)
            strat = self.strategies[best]
            return (
                f"推荐部署策略: {strat['name']}\n"
                f"{'='*40}\n"
                f"说明: {strat['description']}\n"
                f"成本模式: {strat['cost_model']}\n"
                f"适用场景: {strat['suitable_for']}\n\n"
                f"优势:\n"
                + "\n".join(f"  + {p}" for p in strat["pros"])
                + f"\n劣势:\n"
                + "\n".join(f"  - {c}" for c in strat["cons"])
            )

    simulator = DeploymentStrategySimulator()

    print(simulator.compare_strategies())

    # 根据不同场景推荐
    scenarios = [
        {
            "name": "企业内部 HR 助手",
            "requirements": {
                "high_security": True,
                "cost_predictable": True,
                "high_scalability": False,
                "low_complexity": False,
            },
        },
        {
            "name": "面向公众的客服 Agent",
            "requirements": {
                "high_scalability": True,
                "low_complexity": True,
                "high_security": False,
                "cost_predictable": False,
            },
        },
        {
            "name": "金融数据分析平台",
            "requirements": {
                "high_security": True,
                "high_scalability": True,
                "cost_predictable": True,
                "low_complexity": False,
            },
        },
    ]

    for scenario in scenarios:
        print(f"\n场景: {scenario['name']}")
        print(simulator.get_recommendation(scenario["requirements"]))

    # ---- 灰度发布模拟 ----
    print("\n--- 灰度发布流程 ---")

    class CanaryReleaseSimulator:
        """模拟灰度发布过程。"""

        def __init__(self):
            self.phases = [
                {"name": "内部测试", "traffic_percent": 1, "duration": "1 天"},
                {"name": "1% 用户", "traffic_percent": 1, "duration": "2 天"},
                {"name": "10% 用户", "traffic_percent": 10, "duration": "3 天"},
                {"name": "50% 用户", "traffic_percent": 50, "duration": "2 天"},
                {"name": "全量发布", "traffic_percent": 100, "duration": "-"},
            ]
            self.current_phase = 0
            self.error_rates = [0.01, 0.012, 0.015, 0.011, 0.01]  # 模拟错误率

        def advance_phase(self) -> str:
            """推进到下一阶段。"""
            if self.current_phase >= len(self.phases) - 1:
                return "已全量发布，无需推进"

            self.current_phase += 1
            phase = self.phases[self.current_phase]
            error_rate = self.error_rates[self.current_phase]

            # 检查是否可以推进（错误率是否可接受）
            if error_rate > 0.05:  # 5% 错误率阈值
                return f"[回滚] 错误率 {error_rate:.1%} 超过阈值，回滚到上一阶段"

            return (
                f"推进到: {phase['name']}\n"
                f"  流量比例: {phase['traffic_percent']}%\n"
                f"  预计持续: {phase['duration']}\n"
                f"  当前错误率: {error_rate:.1%}\n"
                f"  状态: ✓ 健康，可继续推进"
            )

        def get_status(self) -> str:
            """获取当前灰度状态。"""
            phase = self.phases[self.current_phase]
            result = "灰度发布状态:\n"
            for i, p in enumerate(self.phases):
                status = "● 当前" if i == self.current_phase else ("○ 已完成" if i < self.current_phase else "○ 待执行")
                result += f"  {status} - {p['name']} ({p['traffic_percent']}%)\n"
            return result

    canary = CanaryReleaseSimulator()
    print(canary.get_status())

    for i in range(4):
        print(f"\n推进 {i + 1}:")
        print(canary.advance_phase())
        print(canary.get_status())

if __name__ == "__main__":
    example_5()
