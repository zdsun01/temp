from src.simulation.market_env import AuctionEnv
from src.simulation.bid_simulator import BidSimulator
from src.simulation.auction_engine import SecondPriceAuction
from src.features.feature_store import LocalFeatureStore
from src.utils.helpers import load_yaml
import numpy as np

# 加载配置
cfg = load_yaml("config/training.yaml")

# 创建特征存储
fs = LocalFeatureStore("data/processed")
fs.load()

# 创建组件
sim = BidSimulator(landscape_path="artifacts/bid_landscape.pkl")
auction = SecondPriceAuction()

# 准备数据
import pandas as pd
imp_df = pd.read_csv("data/raw/impressions.csv").head(100)

# 生成更真实的点击数据
np.random.seed(42)
imp_df["clicked"] = np.random.rand(len(imp_df)) < 0.1  # 10%点击率

# 创建环境
env = AuctionEnv(imp_df, fs, sim, auction)

obs, _ = env.reset()
done = False
total_reward = 0.0

while not done:
    market_price = sim.sample_market_price()
    print(f"竞争对手出价: {market_price:.3f}")
    # 使用规则基础策略
    from src.bidding.bid_strategy import rule_based_bid
    
    pctr = 0.1
    pcvr = 0.02
    value = 200

    bid = rule_based_bid(pctr, pcvr, value, max_bid=10.0)
    # 确保出价比例合理
    bid_ratio = max(0.4, min(bid, 0.9))  # 限制在0.1-0.9之间
    
    print(f"原始出价: {bid:.3f}, 出价比例: {bid_ratio:.3f}")
    
    obs, reward, done, truncated, info = env.step([bid_ratio])
    total_reward += reward
    
    # 打印详细信息
    print(f"Step {env.idx}: Bid={bid_ratio:.3f}, Reward={reward:.3f}, Cost={info['cost']:.3f}, Clicked={info['clicked']}")

print("Episode reward:", total_reward)