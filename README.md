# Autonomous Driving Safety Agent MVP

一个本地确定性驾驶决策模拟器：运行行人横穿、邻车加塞、前车静止三类事件，输出 TTC、规划动作和独立安全监护结果。

> 这是用于学习 Agent 状态闭环的决策模拟器，不连接车辆，不输出真实控制指令。

## 运行

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 18124
```

打开 <http://127.0.0.1:18124>。

## Agent 链路

`场景观测 → TTC 风险评估 → 行为决策 → 轨迹安全边界 → 降级/接管`

真实自动驾驶系统需要车规硬件、实时操作系统、仿真与道路测试；本 MVP 只保留可解释的安全决策接口。

## 测试

```bash
pytest -q
```
