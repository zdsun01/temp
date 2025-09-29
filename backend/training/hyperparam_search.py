import pandas as pd
import numpy as np
from src.models.rl_agent import PPOAgent
from src.simulation.market_env import AuctionEnv
from src.features.feature_store import LocalFeatureStore
from src.simulation.bid_simulator import BidSimulator
from src.simulation.auction_engine import SecondPriceAuction
from itertools import product


def run_experiment(alpha, gamma):
    fs = LocalFeatureStore("data/processed")
    fs.load()

    imp_df = pd.read_csv("data/raw/impressions.csv")
    clk_df = pd.read_csv("data/raw/clicks.csv")
    imp_df["clicked"] = imp_df["request_id"].isin(set(clk_df.request_id.values))

    sim = BidSimulator("artifacts/bid_landscape.pkl")
    engine = SecondPriceAuction()

    env = AuctionEnv(
        imp_df=imp_df.head(5000),
        feature_store=fs,
        bid_simulator=sim,
        auction_engine=engine,
        max_bid=5.0,
        click_value=50.0
    )

    agent = PPOAgent(input_dim=20, max_bid=5.0, alpha=alpha, gamma=gamma)

    for episode in range(5):
        s, _ = env.reset()
        done = False
        states, ratios, actions, rewards = [], [], [], []
        while not done:
            bid, r = agent.select_action(s)
            s_, reward, done, _, _ = env.step([r])
            states.append(s)
            ratios.append(r)
            actions.append(bid)
            rewards.append(reward)
            s = s_
        agent.update(states, ratios, actions, rewards)

    ctr = sum(env.imp_df.clicked[:env.idx]) / env.idx
    cost = sum(env.step([0])[4]['cost'] for _ in range(env.idx))
    return ctr, cost


if __name__ == '__main__':
    search_space = {
        'alpha': [0.001, 0.005],
        'gamma': [0.9, 0.95]
    }
    results = []
    for alpha, gamma in product(search_space['alpha'], search_space['gamma']):
        ctr, spend = run_experiment(alpha, gamma)
        results.append((alpha, gamma, ctr, spend))
        print(f"alpha={alpha}, gamma={gamma} | CTR={ctr:.4f}, Spend={spend:.2f}")

    pd.DataFrame(results, columns=["alpha", "gamma", "CTR", "Spend"]).to_csv("logs/hparam_search.csv", index=False)
