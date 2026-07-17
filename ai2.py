import matplotlib.pyplot as plt
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "True"
import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torch.distributions import Categorical

length = 5

num_states = 9*(10**(length-1))
# num_actions = num_states

# learning rate
alpha = 0.1
gamma = 0.9
epsilon = 0.1

episodes_num = 100000

class Environment:
    def __init__(self):
        from game import Game
        self.game = Game(length=length, repetition=True)
        self.game.generate()
    
    def reset(self):
        self.game.__init__(length=length, repetition=True)
        self.game.generate()
        return 10000  # Return initial state
    
    def step(self, action):
        guess = str(action)  # Convert action to a string
        score = self.game.guess(guess)
        reward = score[1] * score[0]  # Reward based on the score (can be modified as needed)
        return reward

class ActorCritic(nn.Module):
    def __init__(self, state_dim, hidden_dim=32):
        super().__init__()

        self.shared = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh()
        )

        # 5 Actor heads: outputs action probabilities, each outputs 10 logits
        self.actors = nn.ModuleList([
            nn.Linear(hidden_dim, 10) for _ in range(length)
        ])

        # Critic: outputs value of the state
        self.critic = nn.Linear(hidden_dim, 1)

    def forward(self, state):
        x = self.shared(state)

        logits_list = [actor(x) for actor in self.actors]
        # Concatenate logits from all heads as a tensor
        logits = torch.stack(logits_list, dim=1)  
        value = self.critic(x)

        return logits, value

    def act(self, state):
        logits, value = self.forward(state)

        dist = Categorical(logits=logits)
        action = dist.sample()

        guess = ''.join([str(a) for a in action[0].tolist()])
        # print(f"Action: {action}, Guess: {guess}, Value: {value.item()}")
    
        log_prob = dist.log_prob(action).sum(dim=1) 
        entropy = dist.entropy().sum(dim=1)

        return action, guess, value, log_prob, entropy

    # def evaluate(self, states, actions):
    #     logits, values = self.forward(states)

    #     dist = Categorical(logits=logits)

    #     log_probs = dist.log_prob(actions)
    #     entropy = dist.entropy()

    #     return log_probs, values.squeeze(), entropy    

agent_model = ActorCritic(state_dim=1)
optimizer = optim.Adam(agent_model.parameters(), lr=alpha)
env = Environment()

history = []
for episode in range(episodes_num):
    state = env.reset()
    print(f"Episode {episode+1}, State: {state}", end="\r")
    episode_hist = []
    steps = 0
    while not env.game.game_over():
        state_tensor = torch.tensor([[state]], dtype=torch.float32)
        action, guess, value, log_prob, entropy = agent_model.act(state_tensor)
        # value is the critic's estimate of the value of the current state
        reward = env.step(guess)
        steps+=1
        reward -= 0.09*steps  # Penalize for taking more steps
        reward_tensor = torch.tensor([[reward]], dtype=torch.float32)
        advantage = reward_tensor - value
        actor_loss = -log_prob * advantage.detach()  # Actor loss
        critic_loss = advantage ** 2  # Critic loss
        entropy_bonus = entropy.sum()  # Entropy bonus to encourage exploration
        loss = actor_loss + critic_loss*0.5 - 0.01 * entropy 
        episode_hist.append(
            {"state":state, 
             "guess": guess, 
             "reward": reward,
             "value": value.item(), 
             "loss": loss.item(), 
             "actor_loss": actor_loss.item(), 
             "critic_loss": critic_loss.item(), 
             "log_prob": log_prob.item(), 
             "entropy": entropy.item()})
        # print(f"""
        #       \nGuess: {guess},
        #       \nReward: {reward}, 
        #       \nLoss: {loss.item()}, 
        #       \nActor Loss: {actor_loss.item()},
        #       \nCritic Loss: {critic_loss.item()},
        #       \nAdvantage: {advantage.item()}, 
        #       \nEntropy: {entropy.item()}, 
        #       \nValue: {value.item()}, 
        #       \nLog Prob: {log_prob.item()}, 
        #       \nAction: {action}, 
        #       \nState: {state}, 
        #       \nScore: {env.game.score},""")
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        state = int(guess)  # Update state (can be modified as needed)
        if steps > 500:  # Prevent infinite loops
            # print("Too many steps, breaking out of the loop.")
            break

    
    history.append({
        "episode": episode,
        "history": episode_hist,
        "steps": steps,
    })
        
i = 0
plt.figure(figsize=(10, 5))
# for episode in history:
#     i += 1
    # print(f"Episode {i} History:")

    # for step in episode:
        # print(f"State: {step[0]}, Guess: {step[1]}, Reward: {step[2]}, Value: {step[3]}, Loss: {step[4]}, Actor Loss: {step[5]}, Critic Loss: {step[6]}, Log Prob: {step[7]}, Entropy: {step[8]}")
        # plt.plot(step[2], label=f'Episode {i} Reward')
        # plt.plot(step[2], label=f'Episode {episode+1} Reward')

# rewards = [step[2] for episode in history for step in episode]
rewards = [step["reward"] for episode in history for step in episode["history"]]
steps = [episode["steps"] for episode in history]
plt.plot(steps)
plt.xlabel("Episodes")
plt.ylabel("Steps")
# plt.title(f"Episode {i} Performance")
plt.show(block=True)
plt.plot(rewards)
plt.xlabel("Step")
plt.ylabel("Reward")
# plt.title(f"Episode {i} Performance")
plt.show(block=True)
