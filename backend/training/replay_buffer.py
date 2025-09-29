import random
import numpy as np
from collections import deque


class ReplayBuffer:
    """
    标准经验回放缓存器（用于 DQN/DDPG/PPO）
    """
    def __init__(self, capacity=10000):
        self.buffer = deque(maxlen=capacity)

    def push(self, state, action, reward, next_state, done):
        self.buffer.append((state, action, reward, next_state, done))

    def sample(self, batch_size):
        batch = random.sample(self.buffer, batch_size)
        state, action, reward, next_state, done = map(np.array, zip(*batch))
        return state, action, reward, next_state, done

    def __len__(self):
        return len(self.buffer)


if __name__ == '__main__':
    buf = ReplayBuffer(capacity=100)
    for i in range(10):
        buf.push(np.array([i]), i, i * 0.5, np.array([i+1]), False)

    s, a, r, s_, d = buf.sample(5)
    print("Sampled:", s, a, r)
