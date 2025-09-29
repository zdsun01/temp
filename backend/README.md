# AuroraBid: 强化学习驱动的实时广告竞价与预算优化引擎

AuroraBid 是一个工业级的 **RTB（Real-Time Bidding）仿真与训练平台**，用于在 **毫秒级** 决策约束下，利用 **强化学习 / Contextual Bandit** 优化广告出价与预算分配。它覆盖了从 **数据与特征工程 → 市场出价分布建模（Bid Landscape）→ 拍卖仿真（Second-Price）→ RL 训练与在线服务** 的完整链路，支持 **单/多 Campaign**、**约束 RL（Constrained MDP）**、**带预算节奏的策略学习** 等高级能力。

> 适用对象：DSP/广告平台研发、增长分析团队、ML/ RL 研究与工程团队、需要在有限预算下最大化 ROI/GMV 的业务。

---

## 核心能力

* **市场仿真**：基于历史日志（曝光/点击/转化）拟合 **Bid Landscape**，采样生成 **竞争者出价流**。
* **拍卖引擎**：可插拔的 **Second-Price Auction**，支持胜负判定与清算价计算。
* **强化学习策略**：PPO/DDPG/TD3 等可选；也支持 **LinUCB / Thompson / NeuralUCB** 的 Bandit 快速探索。
* **预算与频控**：多 Campaign 的 **Budget-aware Policy** 与 **约束 RL**，避免 **提前烧空（burn-out）**。
* **在线服务雏形**：FastAPI 推理接口 + 轻量延迟监控（便于后续接入生产环境）。
* **可解释评估**：内置 ROI / CTR / CVR / GMV 指标与 A/B 评估、学习曲线与价格分布可视化。

---

## 目录结构

```
AuroraBid/
│── README.md                     # 本文件
│── requirements.txt             # Python 依赖
│── setup.py                     # 可选：pip install -e .
│
├── config/                      # 统一配置
│   ├── training.yaml            # 强化学习训练参数（算法、超参、奖励函数等）
│   ├── serving.yaml             # 在线服务（端口、批量、缓存、延迟阈值）
│   ├── budget.yaml              # 预算策略（节奏/上限/约束）
│   └── logging.yaml             # 日志等级、落盘、格式
│
├── data/
│   ├── raw/                     # 原始日志（impression/click/conversion）
│   ├── processed/               # 清洗/聚合/打特征
│   └── schema.json              # 数据字段与类型定义
│
├── src/
│   ├── features/                # 特征工程（实时/离线）
│   │   ├── user_features.py     # 用户画像/embedding
│   │   ├── context_features.py  # 时间/地域/设备/媒体/广告位
│   │   ├── history_features.py  # 行为序列（浏览/点击）
│   │   └── feature_store.py     # Kafka/Redis/本地缓存的统一接口（可本地mock）
│   │
│   ├── simulation/              # 实时竞价仿真
│   │   ├── bid_simulator.py     # 竞争者出价生成（基于 Bid Landscape 采样）
│   │   ├── auction_engine.py    # 二价拍卖：胜负判定与清算价
│   │   └── market_env.py        # Gym 环境：state/action/reward/step/reset
│   │
│   ├── models/                  # 预测 & 强化学习
│   │   ├── ctr_model.py         # CTR 预估（Wide&Deep / DeepFM 等）
│   │   ├── cvr_model.py         # CVR 预估
│   │   ├── bid_landscape.py     # 市场出价分布建模与拟合/采样
│   │   ├── rl_agent.py          # RL 智能体（PPO/DDPG/TD3 可选）
│   │   └── bandit_agent.py      # LinUCB / Thompson / NeuralUCB
│   │
│   ├── bidding/                 # 出价与预算
│   │   ├── bid_strategy.py      # eCPM 出价：eCPM = CTR * CVR * Value
│   │   ├── budget_controller.py # 预算消耗率/节奏控制（含日内分段）
│   │   ├── multi_campaign_rl.py # 多 Campaign 协同优化（multi-agent）
│   │   └── constrained_rl.py    # 约束强化学习（Lagrangian/Constrained MDP）
│   │
│   ├── serving/                 # 在线服务雏形（便于联调与压测）
│   │   ├── api.py               # FastAPI/uvicorn 接口（/bid、/health）
│   │   ├── model_server.py      # 模型加载/热更新/缓存
│   │   └── latency_monitor.py   # 请求时延统计、超时熔断占位
│   │
│   └── utils/                   # 通用组件
│       ├── metrics.py           # ROI/CTR/CVR/GMV 等指标
│       ├── logger.py            # 统一日志
│       └── helpers.py           # 序列化、配置加载、种子设置等
│
├── training/
│   ├── offline_rl.py            # 离线 RL（基于历史日志的反事实训练）
│   ├── online_rl.py             # 在线/增量更新（可与仿真或真实流联动）
│   ├── hyperparam_search.py     # 超参搜索（Optuna/Ray Tune）
│   ├── replay_buffer.py         # 经验回放
│   └── reward_design.py         # 奖励函数设计（ROI/GMV/约束惩罚等）
│
├── experiments/
│   ├── ab_test_results.csv      # A/B 结果（示例/占位）
│   ├── rl_vs_rulebased.md       # RL vs 规则出价 对比报告
│   └── latency_benchmark.md     # 延迟压测记录（本地/服务）
│
└── reports/
    ├── visualizations/          # 学习曲线、Qini 曲线、价格分布等图
    ├── uplift_summary.md        # 策略收益总结与业务解读
    ├── business_value.md        # 业务价值与上线方案（对外展示友好）
    └── system_architecture.png  # 架构图（占位，自行替换）
```

---

## 环境准备

### 1) 系统与工具

* Python **3.10+**（建议 3.10/3.11）
* pip / venv（或 conda）
* 可选：Poetry / pyenv
* 可选：Kafka、Redis（本地可用 mock / 关闭）

### 2) 创建虚拟环境并安装依赖

# 克隆项目

git clone <your-repo-url> aurorabid
cd aurorabid

# 创建虚拟环境（venv 示例）

python3 -m venv .venv
source .venv/bin/activate   # Windows: .\.venv\Scripts\activate

# 安装依赖

pip install -U pip
pip install -r requirements.txt

# 开发模式（可选）

pip install -e .

> 如果使用 **Poetry**：
>
> ```bash
> poetry install
> poetry shell
> ```

### 3) 目录与数据

* 将你的日志数据（impression/click/conversion）放入 `data/raw/`。
* 跑特征脚本/ETL 后生成 `data/processed/`。
* 根据你的数据字段更新 `data/schema.json`。

---

## 配置文件说明（关键项）

### `config/training.yaml`（示例片段）

```yaml
algo: PPO                    # PPO / DDPG / TD3 / Bandit
seed: 42
env:
  name: AuctionEnv
  max_steps: 200000
  reward:
    type: roi                # roi | gmv | cvr_weighted
    click_value: 1.0
    conv_value: 50.0
constraints:
  budget_cap: 100000         # 日预算上限
  burn_rate_targets:         # 分时消耗节奏目标
    - { hour: 10, pct: 0.25 }
    - { hour: 14, pct: 0.55 }
    - { hour: 20, pct: 0.90 }
model:
  policy_hidden_sizes: [256, 128]
  value_hidden_sizes:  [256, 128]
opt:
  lr: 3e-4
  batch_size: 4096
  gamma: 0.99
eval:
  interval_steps: 5000
  episodes: 20
save:
  dir: checkpoints/
  interval_steps: 10000
```

### `config/budget.yaml`（示例片段）

```yaml
campaigns:
  - id: camp_A
    daily_budget: 50000
    priority: 1
  - id: camp_B
    daily_budget: 30000
    priority: 2
freq_capping:
  user_day: 5
guardrails:
  min_ctr: 0.001
  max_bid_ecpm: 120
```

### `config/serving.yaml`（示例片段）

```yaml
server:
  host: 0.0.0.0
  port: 8080
  timeout_ms: 40
cache:
  enabled: true
  ttl_ms: 3000
```

---

## 快速开始（从仿真到训练）

### A. 运行最小仿真（生成市场对手出价 + 拍卖）

```bash
# 1) 拟合 Bid Landscape（如使用 data/processed/ 统计价分布）
## python -m src.models.bid_landscape --fit --input data/processed/ --out artifacts/bid_landscape.pkl (original one)
## arguments: --input, --output, --plot
## input should be a csv file including "win_price" (only data/raw/impressions.csv)
python -m src.models.bid_landscape --input data/raw/impressions.csv --output artifacts/bid_landscape.pkl

# process raw data (for arguments, all use the default value in the example)
python src/features/user_features.py --input data/raw/users.csv --output data/processed/user_embeddings.csv --n_components 3
python src/features/context_features.py --input data/raw/context.csv --output data/processed/context_features.csv   
python src/features/history_features.py --impression data/raw/impressions.csv --click data/raw/clicks.csv --conversion data/raw/conversions.csv --output data/processed/history_features.csv

# 2) 启动仿真环境并跑一段测试 episode（Bandit/RL 可二选一）--> test_demo.py

python - <<'PY'
from src.simulation.market_env import AuctionEnv
from src.simulation.bid_simulator import BidSimulator
from src.simulation.auction_engine import SecondPriceAuction
from src.utils.helpers import load_config

cfg = load_config("config/training.yaml")
sim = BidSimulator(landscape_path="artifacts/bid_landscape.pkl")
auction = SecondPriceAuction()
env = AuctionEnv(cfg, bid_simulator=sim, auction_engine=auction)

obs, _ = env.reset()
done = False
total_reward = 0.0
while not done:
    # 演示：用一个简单策略（如 eCPM 出价）
    from src.bidding.bid_strategy import ecpm_bid
    bid = ecpm_bid(obs)
    obs, reward, done, truncated, info = env.step(bid)
    total_reward += reward
print("Episode reward:", total_reward)
PY
```

### B. 训练 RL 策略（离线/仿真）

```bash
# 离线强化学习（基于历史日志构建的 env/replay）
# python training/offline_rl.py --config config/training.yaml
# 作为脚本运行
python -m training.offline_rl --config config/training.yaml

# 在线/仿真训练（与 AuctionEnv 交互）
python training/online_rl.py --config config/training.yaml
```

> 训练产物（模型/策略）默认保存在 `checkpoints/`（可在 `training.yaml` 指定）。

### C. 评估与可视化

```bash
# 评估策略收益（ROI/GMV/CTR/CVR）
python - <<'PY'
from src.utils.metrics import evaluate_policy
from src.utils.helpers import load_checkpoint
policy = load_checkpoint("checkpoints/best.pt")
metrics = evaluate_policy(policy, episodes=50)
print(metrics)
PY

# 生成图表（学习曲线、价格分布等）输出到 reports/visualizations/
# 具体图生成功能可在训练脚本或 notebooks 中调用
```

### D. 启动在线服务雏形（本地联调）

```bash
# 启动 API 服务
uvicorn src.serving.api:app --host 0.0.0.0 --port 8080

# 示例请求（返回出价）
curl -X POST "http://localhost:8080/bid" -H "Content-Type: application/json" -d '{
  "user": {"uid": "u123", "age": 27, "seg": "music_lover"},
  "context": {"hour": 18, "geo": "NY", "device": "ios"},
  "adslot": {"slot_id": "s01", "floor_price": 2.5}
}'
```

---

## 数据要求（最低字段）

* **Impression**：`request_id, user_id, adslot_id, timestamp, floor_price, win_price(optional)`
* **Click**：`request_id, click_timestamp`
* **Conversion**：`request_id, conv_timestamp, conv_value(optional)`
* **Context**：`device/os/geo/hour/placement` 等
* **User**（可选）：`age/sex/segments/embeddings` 等

> 实际字段以你的 `data/schema.json` 为准；`features/` 模块会基于 schema 生成/拼接特征。

---

## 指标体系（内置）

* **收益类**：`ROI, GMV, revenue`
* **效果类**：`CTR, CVR`
* **成本类**：`CPC, CPA, eCPM`
* **竞价类**：`win_rate, avg_clear_price`
* **预算类**：`burn_rate（分时）, pacing error（与目标节奏偏差）`

---

## 可插拔设计

* **Bid Landscape**：支持对数正态 / Gamma / 核密度 / 分层（媒体/地域/时段）拟合与采样。
* **Auction Engine**：默认二价拍卖，可扩展一价/混合，加保留价、保底等机制。
* **Agent**：`rl_agent.py` / `bandit_agent.py` 可自由切换或组合；多智能体在 `multi_campaign_rl.py`。
* **约束**：在 `constrained_rl.py` 中通过拉格朗日罚项或 CMDP 实现预算与风险约束。

---

## 开发与调试建议

* 本地首次运行建议先：

  1. 用小样本拟合 **Bid Landscape**；
  2. 用 **Bandit** 跑一个短 episode；
  3. 再切换到 **PPO** 等 RL 训练，逐步增加步数。
* `logging.yaml` 调整日志等级到 `INFO/DEBUG`，便于观察拍卖与策略行为。
* 若无 Kafka/Redis，可在 `feature_store.py` 中使用 **内存/本地文件** 实现 mock。

---

## 常见问题（FAQ）

**Q1: 没有真实日志，能跑吗？**
可以。用 `models/bid_landscape.py` 生成 **合成分布**，或直接在 `bid_simulator.py` 使用内置参数化分布采样。

**Q2: 预算提前烧空怎么办？**
开启 `budget.yaml` 的节奏目标（`burn_rate_targets`），并使用 `constrained_rl.py` 加入约束罚项；或在 `budget_controller.py` 启用分时动态限额。

**Q3: CTR/CVR 模型一定要先训练吗？**
不强制。你可以先用规则或轻量模型（如逻辑回归）启动，之后换成 DeepFM/DIN。`bid_strategy.py` 会自动接入。

**Q4: 延迟相关问题怎么排查？**
先在仿真环境中记录 `latency_monitor.py` 指标；若联调 API，逐项关闭 cache/批量，定位瓶颈（特征拼接/模型推理/IO）。

---

## 免责声明

本项目用于研究与教学。将策略用于生产前，需在 **受控灰度** 与 **强监控** 环境中充分验证，以满足延迟、安全、合规与业务 KPI 约束。

---
