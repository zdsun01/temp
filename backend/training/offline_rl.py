import pandas as pd
import numpy as np
from src.models.rl_agent import PPOAgent
from src.features.feature_store import LocalFeatureStore


class OfflineReplayBuffer:
    def __init__(self):
        self.states = []
        self.ratios = []
        self.actions = []
        self.rewards = []

    def add(self, state, ratio, action, reward):
        self.states.append(state)
        self.ratios.append(ratio)
        self.actions.append(action)
        self.rewards.append(reward)

    def to_tensor(self):
        return self.states, self.ratios, self.actions, self.rewards


if __name__ == '__main__':
    # Load pre-collected data
    imp_df = pd.read_csv("data/raw/impressions.csv", parse_dates=['timestamp'])
    clk_df = pd.read_csv("data/raw/clicks.csv")
    imp_df["clicked"] = imp_df["request_id"].isin(set(clk_df.request_id.values))

    fs = LocalFeatureStore("data/processed")
    fs.load()

    agent = PPOAgent(input_dim=26, max_bid=5.0)
    buffer = OfflineReplayBuffer()

    for _, row in imp_df.iterrows():
        uid, slot, req_id = row["user_id"], row["adslot_id"], row["request_id"]
        feats = fs.get_combined_feature(uid, slot, req_id)
        if feats is None:
            continue

        state = np.array(list(feats.values()), dtype=np.float32)
        bid_price, ratio = agent.select_action(state)
        reward = 50.0 if row["clicked"] else 0
        cost = row.get("win_price", 2.5)
        reward -= cost

        buffer.add(state, ratio, bid_price, reward)

    print("Collected offline transitions:", len(buffer.states))
    s, r, a, rew = buffer.to_tensor()
    agent.update(s, r, a, rew)
    agent.save("checkpoints/rl_offline.pt")
    print("Offline agent saved to checkpoints/rl_offline.pt")
