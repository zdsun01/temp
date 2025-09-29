在程序化⼴告⽣态中，⼴告平台通过 Real-Time Bidding (RTB) 实现⼴告实时竞价与展⽰。
⼴告主希望在固定预算下最⼤化 ROI（点击率、转化率、GMV），⽽⼴告平台则需在毫秒级内完成⽤户理解、出价预测与竞价决策。
AuroraBid 支持多种出价策略，从简单的规则策略到复杂的强化学习策略：规则出价，contextual bandit策略以及强化学习策略

## 1. 系统架构

### **整体架构图**：

```
┌─────────────────────────────────────────────────────────────────┐
│                    AuroraBid 系统架构                           │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   数据层        │    │   特征层        │    │   模型层        │
│  (Data Layer)   │    │ (Feature Layer) │    │ (Model Layer)   │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ • users.csv     │    │ • 用户特征      │    │ • CTR模型       │
│ • context.csv   │    │ • 上下文特征    │    │ • CVR模型       │
│ • impressions   │    │ • 历史特征      │    │ • Bid Landscape │
│ • clicks.csv    │    │ • 特征存储      │    │ • RL智能体      │
│ • conversions   │    │ • 特征组合      │    │ • Bandit智能体  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   策略层        │    │   仿真层        │    │   服务层        │
│(Strategy Layer) │    │(Simulation Layer)│   │(Service Layer)  │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ • 规则出价      │    │ • 拍卖环境      │    │ • API接口       │
│ • Bandit出价    │    │ • 市场模拟      │    │ • 模型服务      │
│ • RL出价        │    │ • 竞价引擎      │    │ • 延迟监控      │
│ • 预算控制      │    │ • 奖励计算      │    │ • 在线预测      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **核心组件**：

```
src/
├── features/           # 特征工程
│   ├── feature_store.py    # 特征存储接口
│   ├── user_features.py    # 用户特征处理
│   ├── context_features.py # 上下文特征处理
│   └── history_features.py # 历史特征处理
|
├── simulation/         # 仿真环境
│   ├── market_env.py       # 强化学习环境
│   ├── bid_simulator.py    # 市场出价模拟器
│   └── auction_engine.py   # 拍卖引擎
|
├── models/             # 机器学习模型
│   ├── rl_agent.py         # PPO强化学习智能体
│   ├── bandit_agent.py     # LinUCB智能体
│   ├── bid_landscape.py    # 市场出价分布模型
│   ├── ctr_model.py        # 点击率预估模型
│   └── cvr_model.py        # 转化率预估模型
|
├── bidding/            # 出价策略
│   ├── bid_strategy.py     # 出价策略封装
│   ├── budget_controller.py # 预算控制器
│   └── constrained_rl.py    # 约束强化学习
|
├── serving/            # 在线服务
│   ├── api.py              # FastAPI接口
│   ├── model_server.py     # 模型服务
│   └── latency_monitor.py  # 延迟监控
|
└── training/           # 训练流程
    ├── offline_rl.py       # 离线强化学习
    ├── online_rl.py        # 在线强化学习
    └── hyperparam_search.py # 超参数搜索
```

## 2. 数据处理

### **原始数据** (`data/raw/`)：

```
data/raw/
├── users.csv          # 用户数据：user_id, age, gender, segment
├── context.csv        # 上下文数据：adslot_id, media, device, os, geo, hour
├── impressions.csv    # 曝光数据：request_id, user_id, adslot_id, timestamp, floor_price
├── clicks.csv         # 点击数据：request_id, click_timestamp
└── conversions.csv    # 转化数据：request_id, conv_timestamp, conv_value
```

### **特征工程**：

```bash
# 1. 用户特征处理：对用户ID进行哈希编码，性别兴趣编码，年龄标准化
python src/features/user_features.py --input data/raw/users.csv --output data/processed/user_embeddings.csv

# 2. 上下文特征处理：对广告位置，设备，地域，时间信息等编码
python src/features/context_features.py --input data/raw/context.csv --output data/processed/context_features.csv

# 3. 历史行为特征处理：计算曝光次数，累计点击次数，累计转化次数，最近点击次数，平均点击间隔，距离上次点击的时间间隔，最近一小时点击频率
python src/features/history_features.py --impression data/raw/impressions.csv --click data/raw/clicks.csv --conversion data/raw/conversions.csv --output data/processed/history_features.csv
```

### **处理后的特征** (`data/processed/`)：

```
data/processed/
├── user_embeddings.csv      # 用户特征向量
├── context_features.csv     # 上下文特征向量
└── history_features.csv     # 历史行为特征向量
```

## 3. 出价策略

### **策略类型**：

AuroraBid 支持多种出价策略，从简单的规则策略到复杂的强化学习策略：

#### **3.1 Rule-based 策略 (规则出价)**

```python
# 核心公式：eCPM = pCTR × pCVR × ConversionValue
# 出价 = min(eCPM, max_bid)

def rule_based_bid(pctr: float, pcvr: float, value: float, max_bid: float = 10.0) -> float:
    ecpm = compute_ecpm(pctr, pcvr, value)
    bid = min(ecpm, max_bid)
    return bid

def compute_ecpm(pctr: float, pcvr: float, value: float) -> float:
    return pctr * pcvr * value
```

**运作流程**：

1. **特征输入**：用户特征、上下文特征、历史特征
2. **模型预测**：CTR模型预测点击率，CVR模型预测转化率
3. **价值设定**：设定转化价值（如50元）
4. **eCPM计算**：`ecpm = pctr × pcvr × value`
5. **出价决策**：`bid = min(ecpm, max_bid)`

**具体示例**：

```python
# 高价值用户场景
pctr = 0.08    # 8%点击率
pcvr = 0.05    # 5%转化率  
value = 100    # 转化价值100元
ecpm = 0.08 × 0.05 × 100 = 0.4元
bid = min(0.4, 5.0) = 0.4元
```

#### **3.2 Contextual Bandit 策略**

```python
# 使用LinUCB算法进行上下文感知的出价
bandit_agent = LinUCBAgent(input_dim=26, alpha=0.3, max_bid=5.0)
bid = bandit_agent.select_action(context_vector)
```

#### **3.3 强化学习策略**

```python
# 使用PPO算法学习最优出价策略
rl_agent = PPOAgent(input_dim=26, max_bid=5.0)
bid_price, ratio = rl_agent.select_action(state)
```

### **策略选择**：

```python
strategy = BidStrategyWrapper(
    strategy_type='rule',  # 'rule' | 'bandit' | 'rl'
    model_dict={
        'ctr': ctr_model,      # CTR预测模型
        'cvr': cvr_model,      # CVR预测模型
        'bandit': bandit_agent, # Bandit智能体
        'rl': rl_agent,        # RL智能体
        'max_bid': MAX_BID     # 最大出价限制
    }
)

# 执行出价
bid_price = strategy.bid(feature_dict)
```

## 4. 强化学习训练 (RL Training)

### **离线训练** (`training/offline_rl.py`)：

```python
# 基于历史数据的批量训练
for _, row in imp_df.iterrows():
    # 获取特征
    feats = fs.get_combined_feature(uid, slot, req_id)
    state = np.array(list(feats.values()))
  
    # 策略执行
    bid_price, ratio = agent.select_action(state)
  
    # 奖励计算（基于历史结果）
    reward = click_value if row["clicked"] else 0
    reward -= cost
  
    # 存储经验
    buffer.add(state, ratio, bid_price, reward)

# 批量更新策略
agent.update(states, ratios, actions, rewards)
```

### **在线训练** (`training/online_rl.py`)：

```python
# 实时环境交互训练
for episode in range(EPISODES):
    state, _ = env.reset()
    done = False
  
    while not done:
        # 策略选择动作
        bid_price, ratio = agent.select_action(state)
        action = [ratio]
      
        # 环境交互
        next_state, reward, done, _, _ = env.step(action)
      
        # 记录经验
        states.append(state)
        rewards.append(reward)
        state = next_state
  
    # 策略更新
    agent.update(states, old_ratios, actions, rewards)
```

## 5. 仿真环境 (Simulation Environment)

### **环境组件**：

```python
# 创建仿真环境
env = AuctionEnv(
    imp_df=imp_df,           # 曝光数据
    feature_store=fs,        # 特征存储
    bid_simulator=sim,       # 市场模拟器
    auction_engine=engine,   # 拍卖引擎
    max_bid=10.0,           # 最大出价
    click_value=50.0        # 点击价值
)
```

### **环境接口**：

```python
# Gym标准接口
obs, _ = env.reset()           # 重置环境
next_obs, reward, done, _, info = env.step(action)  # 执行动作
```

## 6. 智能体模型 (Agent Model)

### **PPO智能体**：

```python
class PPOAgent:
    def __init__(self, input_dim, max_bid=10.0):
        self.actor = Actor(input_dim)      # 策略网络
        self.optimizer = optim.Adam(...)   # 优化器
  
    def select_action(self, state):
        # 神经网络前向传播
        bid_ratio = self.actor(state_tensor).item()
        bid_price = bid_ratio * self.max_bid
        return bid_price, bid_ratio
  
    def update(self, states, old_ratios, actions, returns):
        # PPO算法更新策略
        # 重要性采样 + 裁剪目标函数
```

## 7. 完整训练流程 (Complete Training Pipeline)

### **步骤1：环境准备**

```bash
# 创建必要目录
mkdir -p artifacts checkpoints

# 生成特征文件
python src/features/user_features.py --input data/raw/users.csv --output data/processed/user_embeddings.csv
python src/features/context_features.py --input data/raw/context.csv --output data/processed/context_features.csv
python src/features/history_features.py --impression data/raw/impressions.csv --click data/raw/clicks.csv --conversion data/raw/conversions.csv --output data/processed/history_features.csv

python src/features/create_ctr_data.py
python src/features/create_cvr_data.py

```

### **步骤2：Bid Landscape训练**

```bash
# 训练市场出价分布模型
python src/models/bid_landscape.py --input data/raw/impressions.csv --output artifacts/bid_landscape.pkl
```

### **步骤3：CTR，CVR模型训练(For Rule Based Model)**

```bash
python -m src.models.ctr_model --data data/processed/ctr_training_data.csv --output checkpoints/ctr_model.pt
python -m src.models.cvr_model --data data/processed/cvr_training_data.csv --output checkpoints/cvr_model.pt
```

### **步骤4：强化学习训练**

```bash
# 离线训练（基于历史数据）
python -m training.offline_rl

# 在线训练（仿真环境交互）
python -m training.online_rl
```

### **步骤5：bandit智能体**

bandit_agent.py支持在线训练，因此只需要在每次竞价后立即更新策略，根据实际反馈调整出价，不需要大量历史数据。

### **步骤6：模型评估**

```python
# 单次仿真
python src/simulation/sim_main.py --strategy rule --max_bid 5.0 --budget 5000
python src/simulation/sim_main.py --strategy bandit --max_bid 5.0 --budget 5000  
python src/simulation/sim_main.py --strategy rl --max_bid 5.0 --budget 5000

# 启用详细输出
python src/simulation/sim_main.py --strategy bandit --max_bid 3.0 --budget 3000 --verbose

# 评估模式（运行3次，详细输出）
python src/simulation/sim_main.py --strategy rule --max_bid 6.0 --budget 6000 --evaluate --runs 3 --verbose
```

### **步骤5：在线服务**

```bash
# 启动API服务
uvicorn src.serving.api:app --host 0.0.0.0 --port 8080
```

## 8. 扩展方向

### 超参数搜索逻辑：hyperparam_search.py

1. 功能：快速训练搜索强化学习的最优超参数

### 多广告系列协同：multi_compaign_rl.py

1. 功能：管理多个广告系列的RL智能体
2. 特点：不同产品需要不同策略，因此每个campaign独立学习，中央协调
3. 应用场景：多产品线、多目标用户群体

### 约束优化：constrained_rl.py

1. 功能：在满足约束条件下最大化奖励
2. 特点：可以实现多目标优化（比如CTR + ROI）
3. 应用场景：严格预算控制、ROI优化

### 加入DQN策略来选择出价策略

DQN的动作空间是离散的，但是输出比较稳定，收敛速度较快，PPO需要大量样本才能收敛到稳定策略

因此可以使用分层决策，使用DQN选择出价范围，然后使用PPO在范围内部精细调整

## 总结

AuroraBid是强化学习驱动的实时广告竞价与预算优化引擎

1. **数据处理**：特征工程和特征存储
2. **仿真环境**：广告竞价环境仿真
3. **强化学习**：PPO算法训练出价策略
4. **在线服务**：实时出价决策服务

**核心价值**：让AI学会在广告竞价中做出最优决策
