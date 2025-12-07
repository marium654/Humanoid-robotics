---
sidebar_position: 2
---

# Reinforcement Learning for Humanoid Control

## Overview

Reinforcement Learning (RL) is a powerful approach for training humanoid robots to perform complex behaviors and adapt to dynamic environments. In the context of humanoid robotics, RL can be used for gait learning, balance control, manipulation tasks, and adaptive navigation.

## RL Fundamentals for Robotics

### Core Concepts

Reinforcement Learning involves an agent learning to make decisions by interacting with an environment:

- **State (s)**: The current situation of the robot (joint angles, velocities, sensor readings)
- **Action (a)**: The decision made by the robot (torque commands, movement commands)
- **Reward (r)**: Feedback from the environment (positive for good behavior, negative for bad)
- **Policy (π)**: Strategy that maps states to actions
- **Value Function (V)**: Expected cumulative reward from a given state

### Markov Decision Process (MDP)

Humanoid control can be modeled as an MDP where:
- The environment has Markov property (future state depends only on current state and action)
- The robot learns an optimal policy to maximize cumulative reward
- Actions have immediate and long-term consequences

## Isaac Sim RL Environment

### Setting up RL in Isaac Sim

Isaac Sim provides a robust environment for training RL policies:

```python
import omni
from omni.isaac.core import World
from omni.isaac.core.utils.stage import add_reference_to_stage
from omni.isaac.core.utils.nucleus import get_assets_root_path
from omni.isaac.core.utils.prims import get_prim_at_path
from omni.isaac.core.utils.torch.maths import torch
from pxr import Gf

class HumanoidRLEnvironment:
    def __init__(self):
        # Initialize Isaac Sim world
        self.world = World(stage_units_in_meters=1.0)

        # Setup humanoid robot
        self.setup_humanoid()

        # Setup sensors and actuators
        self.setup_sensors()

        # Setup reward functions
        self.setup_rewards()

    def setup_humanoid(self):
        # Load humanoid robot from USD
        assets_root_path = get_assets_root_path()
        asset_path = assets_root_path + "/Isaac/Robots/Humanoid/humanoid_instanceable.usd"
        add_reference_to_stage(usd_path=asset_path, prim_path="/World/humanoid")

        # Initialize robot
        self.humanoid = self.world.scene.add(
            Humanoid(
                prim_path="/World/humanoid",
                name="humanoid",
                position=[0, 0, 1.5]
            )
        )

    def setup_sensors(self):
        # Setup proprioceptive sensors (joint positions, velocities, etc.)
        # Setup exteroceptive sensors (cameras, IMUs, etc.)
        pass

    def setup_rewards(self):
        # Define reward functions for various tasks
        pass
```

## RL Algorithms for Humanoid Control

### Deep Deterministic Policy Gradient (DDPG)

DDPG is suitable for continuous control tasks like humanoid locomotion:

```python
import torch
import torch.nn as nn
import numpy as np

class Actor(nn.Module):
    def __init__(self, state_dim, action_dim, max_action):
        super(Actor, self).__init__()

        self.l1 = nn.Linear(state_dim, 256)
        self.l2 = nn.Linear(256, 256)
        self.l3 = nn.Linear(256, action_dim)

        self.max_action = max_action

    def forward(self, state):
        a = torch.relu(self.l1(state))
        a = torch.relu(self.l2(a))
        return self.max_action * torch.tanh(self.l3(a))

class Critic(nn.Module):
    def __init__(self, state_dim, action_dim):
        super(Critic, self).__init__()

        # Q1 architecture
        self.l1 = nn.Linear(state_dim + action_dim, 256)
        self.l2 = nn.Linear(256, 256)
        self.l3 = nn.Linear(256, 1)

        # Q2 architecture
        self.l4 = nn.Linear(state_dim + action_dim, 256)
        self.l5 = nn.Linear(256, 256)
        self.l6 = nn.Linear(256, 1)

    def forward(self, state, action):
        sa = torch.cat([state, action], 1)

        q1 = self.l3(torch.relu(self.l2(torch.relu(self.l1(sa)))))
        q2 = self.l6(torch.relu(self.l5(torch.relu(self.l4(sa)))))

        return q1, q2

class DDPGAgent:
    def __init__(self, state_dim, action_dim, max_action):
        self.actor = Actor(state_dim, action_dim, max_action)
        self.actor_target = Actor(state_dim, action_dim, max_action)
        self.critic = Critic(state_dim, action_dim)
        self.critic_target = Critic(state_dim, action_dim)

        # Copy parameters to target networks
        self.actor_target.load_state_dict(self.actor.state_dict())
        self.critic_target.load_state_dict(self.critic.state_dict())

        # Optimizers
        self.actor_optimizer = torch.optim.Adam(self.actor.parameters(), lr=1e-4)
        self.critic_optimizer = torch.optim.Adam(self.critic.parameters(), lr=1e-4)

        # Replay buffer
        self.replay_buffer = ReplayBuffer()

    def select_action(self, state):
        state = torch.FloatTensor(state.reshape(1, -1))
        return self.actor(state).cpu().data.numpy().flatten()
```

### Proximal Policy Optimization (PPO)

PPO is more stable for humanoid control tasks:

```python
import torch
import torch.nn as nn
import torch.optim as optim

class PPOActorCritic(nn.Module):
    def __init__(self, state_dim, action_dim, hidden_dim=256):
        super(PPOActorCritic, self).__init__()

        # Shared feature extractor
        self.feature_extractor = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh()
        )

        # Actor head
        self.actor_mean = nn.Linear(hidden_dim, action_dim)
        self.actor_logstd = nn.Parameter(torch.zeros(1, action_dim))

        # Critic head
        self.critic = nn.Linear(hidden_dim, 1)

    def forward(self, state):
        features = self.feature_extractor(state)

        # Actor
        action_mean = self.actor_mean(features)
        action_logstd = self.actor_logstd.expand_as(action_mean)
        action_std = torch.exp(action_logstd)

        # Critic
        value = self.critic(features)

        return action_mean, action_std, value

class PPOAgent:
    def __init__(self, state_dim, action_dim, lr=3e-4, clip_epsilon=0.2):
        self.policy = PPOActorCritic(state_dim, action_dim)
        self.optimizer = optim.Adam(self.policy.parameters(), lr=lr)
        self.clip_epsilon = clip_epsilon

    def update(self, states, actions, old_log_probs, returns, advantages):
        # Get new action probabilities and values
        action_means, action_stds, values = self.policy(states)

        # Calculate new log probabilities
        dist = torch.distributions.Normal(action_means, action_stds)
        new_log_probs = dist.log_prob(actions).sum(dim=1)

        # Calculate ratio
        ratio = torch.exp(new_log_probs - old_log_probs)

        # Calculate surrogate objectives
        surr1 = ratio * advantages
        surr2 = torch.clamp(ratio, 1 - self.clip_epsilon, 1 + self.clip_epsilon) * advantages
        actor_loss = -torch.min(surr1, surr2).mean()

        # Calculate value loss
        value_loss = nn.MSELoss()(values.squeeze(), returns)

        # Total loss
        total_loss = actor_loss + 0.5 * value_loss

        # Update policy
        self.optimizer.zero_grad()
        total_loss.backward()
        self.optimizer.step()
```

## Humanoid-Specific RL Tasks

### Balance Control

Training a humanoid to maintain balance:

```python
class BalanceReward:
    def __init__(self):
        self.target_height = 0.85  # Target height above ground
        self.upright_tolerance = 0.1  # Tolerance for upright position

    def calculate_reward(self, humanoid_state):
        # Extract relevant state information
        base_pos = humanoid_state['base_position']
        base_quat = humanoid_state['base_orientation']
        base_lin_vel = humanoid_state['base_linear_velocity']
        base_ang_vel = humanoid_state['base_angular_velocity']

        # Reward for staying upright
        z_axis = [0, 0, 1]
        base_up = self.quaternion_rotate_vector(base_quat, z_axis)
        upright_reward = max(0, base_up[2] - (1 - self.upright_tolerance))

        # Reward for maintaining target height
        height_error = abs(base_pos[2] - self.target_height)
        height_reward = max(0, 1 - height_error)

        # Penalty for excessive velocity
        velocity_penalty = -0.1 * (np.linalg.norm(base_lin_vel) + np.linalg.norm(base_ang_vel))

        total_reward = 0.5 * upright_reward + 0.3 * height_reward + 0.2 * velocity_penalty
        return total_reward

    def quaternion_rotate_vector(self, quat, vec):
        # Rotate vector by quaternion
        q = quat
        v = vec
        q_conj = np.array([q[0], -q[1], -q[2], -q[3]])

        # Hamilton product: q * v * q_conj
        v_quat = np.array([0, v[0], v[1], v[2]])
        result = self.hamilton_product(self.hamilton_product(q, v_quat), q_conj)
        return result[1:4]

    def hamilton_product(self, q1, q2):
        # Calculate Hamilton product of two quaternions
        w1, x1, y1, z1 = q1
        w2, x2, y2, z2 = q2

        w = w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2
        x = w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2
        y = w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2
        z = w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2

        return np.array([w, x, y, z])
```

### Locomotion Learning

Training walking gaits for humanoid robots:

```python
class LocomotionReward:
    def __init__(self):
        self.target_speed = 1.0  # Target forward speed
        self.penalty_weight = 0.1

    def calculate_reward(self, humanoid_state, prev_humanoid_state):
        # Extract state information
        base_pos = humanoid_state['base_position']
        prev_base_pos = prev_humanoid_state['base_position']
        base_lin_vel = humanoid_state['base_linear_velocity']
        base_ang_vel = humanoid_state['base_angular_velocity']
        joint_positions = humanoid_state['joint_positions']
        joint_velocities = humanoid_state['joint_velocities']

        # Reward for forward movement
        dt = 1.0 / 60.0  # Assuming 60 Hz simulation
        forward_displacement = base_pos[0] - prev_base_pos[0]
        forward_speed = forward_displacement / dt
        forward_reward = max(0, forward_speed / self.target_speed)

        # Reward for energy efficiency (minimize joint velocities)
        energy_penalty = -self.penalty_weight * np.sum(np.square(joint_velocities))

        # Reward for smooth movement (minimize joint accelerations)
        joint_accelerations = (joint_velocities - prev_humanoid_state['joint_velocities']) / dt
        smoothness_penalty = -0.01 * np.sum(np.square(joint_accelerations))

        # Penalty for falling
        fall_penalty = 0
        if base_pos[2] < 0.5:  # Robot is too close to ground
            fall_penalty = -10.0

        total_reward = 0.6 * forward_reward + 0.2 * energy_penalty + 0.1 * smoothness_penalty + 0.1 * fall_penalty
        return total_reward
```

## Isaac ROS Integration

### RL Policy Deployment

Deploying trained RL policies with Isaac ROS:

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32MultiArray
import torch

class RLController(Node):
    def __init__(self):
        super().__init__('rl_controller')

        # Load trained policy
        self.policy = torch.load('/path/to/trained/policy.pth')

        # Subscribe to sensor data
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        # Publisher for control commands
        self.cmd_pub = self.create_publisher(
            Float32MultiArray,
            '/rl_commands',
            10
        )

        # Timer for control loop
        self.control_timer = self.create_timer(0.033, self.control_loop)  # 30 Hz

        self.current_state = None

    def joint_state_callback(self, msg):
        # Process joint state to create observation
        self.current_state = self.process_joint_state(msg)

    def process_joint_state(self, joint_state_msg):
        # Convert joint states to observation vector
        # This should match the state representation used during training
        observation = np.array([
            joint_state_msg.position,  # Joint positions
            joint_state_msg.velocity,  # Joint velocities
            # Add other relevant state information
        ])
        return observation.flatten()

    def control_loop(self):
        if self.current_state is not None:
            # Convert to tensor
            state_tensor = torch.FloatTensor(self.current_state).unsqueeze(0)

            # Get action from policy
            with torch.no_grad():
                action = self.policy(state_tensor).cpu().numpy().flatten()

            # Publish action
            cmd_msg = Float32MultiArray()
            cmd_msg.data = action.tolist()
            self.cmd_pub.publish(cmd_msg)
```

## Training Strategies

### Curriculum Learning

Gradually increase task difficulty during training:

```python
class CurriculumTrainer:
    def __init__(self):
        self.current_level = 0
        self.level_thresholds = [0.3, 0.6, 0.8, 1.0]  # Performance thresholds
        self.level_descriptions = [
            "Basic balance",
            "Simple movement",
            "Complex terrain",
            "Dynamic obstacles"
        ]

    def update_curriculum(self, performance):
        if performance > self.level_thresholds[self.current_level]:
            if self.current_level < len(self.level_thresholds) - 1:
                self.current_level += 1
                self.get_logger().info(f"Advancing to curriculum level {self.current_level}: {self.level_descriptions[self.current_level]}")
                self.adjust_environment()

    def adjust_environment(self):
        # Adjust environment based on curriculum level
        if self.current_level == 0:
            # Basic flat terrain
            pass
        elif self.current_level == 1:
            # Add slight inclines
            pass
        elif self.current_level == 2:
            # Add obstacles
            pass
        elif self.current_level == 3:
            # Add dynamic elements
            pass
```

### Sim-to-Real Transfer

Techniques for transferring policies from simulation to real robots:

1. **Domain Randomization**: Randomize simulation parameters during training
2. **System Identification**: Model real robot dynamics and match simulation
3. **Adaptive Control**: Use adaptive methods that adjust to real-world conditions

## Isaac Sim RL Training Pipeline

### Training Loop

```python
def train_humanoid_policy():
    # Initialize environment
    env = HumanoidRLEnvironment()
    agent = PPOAgent(state_dim=env.observation_space.shape[0],
                     action_dim=env.action_space.shape[0])

    # Training parameters
    total_timesteps = 2000000
    max_episode_length = 1000
    update_timestep = 2000  # Update policy every N timesteps

    state = env.reset()
    episode_reward = 0
    timestep = 0

    for t in range(total_timesteps):
        # Select action
        action = agent.select_action(state)

        # Take action in environment
        next_state, reward, done, info = env.step(action)

        # Store transition
        agent.replay_buffer.push(state, action, reward, next_state, done)

        state = next_state
        episode_reward += reward
        timestep += 1

        # Update policy periodically
        if timestep % update_timestep == 0:
            agent.update()

        # Reset environment if episode is done
        if done or timestep >= max_episode_length:
            print(f"Episode reward: {episode_reward}")
            state = env.reset()
            episode_reward = 0

        # Save model periodically
        if t % 100000 == 0:
            torch.save(agent.policy.state_dict(), f"humanoid_policy_{t}.pth")
```

## Safety Considerations

### Safe RL for Humanoid Robots

```python
class SafeRLController:
    def __init__(self):
        self.safety_limits = {
            'joint_position': 1.57,  # Max joint angle
            'joint_velocity': 5.0,   # Max joint velocity
            'torque': 100.0,         # Max torque
            'base_velocity': 2.0     # Max base velocity
        }

    def apply_safety_constraints(self, action):
        # Apply safety constraints to actions
        constrained_action = np.clip(action,
                                   -self.safety_limits['torque'],
                                   self.safety_limits['torque'])
        return constrained_action

    def check_safety_conditions(self, state):
        # Check if state is safe
        joint_pos = state['joint_positions']
        joint_vel = state['joint_velocities']

        # Check joint limits
        if np.any(np.abs(joint_pos) > self.safety_limits['joint_position']):
            return False, "Joint position limit exceeded"

        # Check velocity limits
        if np.any(np.abs(joint_vel) > self.safety_limits['joint_velocity']):
            return False, "Joint velocity limit exceeded"

        return True, "Safe"
```

## Performance Evaluation

### Metrics for RL Policies

Evaluate trained policies using multiple metrics:

```python
class PolicyEvaluator:
    def __init__(self):
        self.metrics = {
            'success_rate': 0.0,
            'average_reward': 0.0,
            'episode_length': 0.0,
            'energy_efficiency': 0.0,
            'stability': 0.0
        }

    def evaluate_policy(self, policy, num_episodes=100):
        total_success = 0
        total_reward = 0
        total_length = 0
        total_energy = 0

        for episode in range(num_episodes):
            state = self.env.reset()
            episode_reward = 0
            episode_length = 0
            episode_energy = 0

            for step in range(self.max_episode_length):
                action = policy.select_action(state)
                state, reward, done, info = self.env.step(action)

                episode_reward += reward
                episode_length += 1
                episode_energy += self.calculate_energy(action)

                if done:
                    if info.get('success', False):
                        total_success += 1
                    break

            total_reward += episode_reward
            total_length += episode_length
            total_energy += episode_energy

        # Calculate metrics
        self.metrics['success_rate'] = total_success / num_episodes
        self.metrics['average_reward'] = total_reward / num_episodes
        self.metrics['episode_length'] = total_length / num_episodes
        self.metrics['energy_efficiency'] = total_energy / num_episodes

        return self.metrics

    def calculate_energy(self, action):
        # Calculate energy consumption based on actions
        return np.sum(np.square(action))
```

## Integration with Navigation

### RL-Based Navigation

Combining RL with traditional navigation:

```python
class RLNavigation(Node):
    def __init__(self):
        super().__init__('rl_navigation')

        # RL policy for local navigation decisions
        self.rl_policy = torch.load('/path/to/navigation/policy.pth')

        # Traditional global planner
        self.global_planner = GlobalPlanner()

        # Subscriptions
        self.laser_sub = self.create_subscription(
            LaserScan, '/scan', self.laser_callback, 10
        )
        self.odom_sub = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10
        )

        # Publisher
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

    def laser_callback(self, msg):
        # Process laser scan to create local observation
        observation = self.process_laser_scan(msg)

        # Get action from RL policy
        with torch.no_grad():
            action = self.rl_policy(torch.FloatTensor(observation).unsqueeze(0))

        # Convert to velocity command
        cmd_vel = Twist()
        cmd_vel.linear.x = action[0].item()
        cmd_vel.angular.z = action[1].item()

        self.cmd_pub.publish(cmd_vel)
```

## Next Steps

After implementing reinforcement learning, proceed to:
- [Add Isaac ROS Graph Diagrams](../isaac-sim/setup.md)
- [Add Nav2 Configuration Examples](./nav2-config-examples.md)
- [Add Synthetic Dataset Examples](../perception/synthetic-data.md)
- [Continue with Module 4 (VLA)](../../module-4-vla/vision-language/foundations.md)

## Cross-References

- [ROS 2 Concepts](../../module-1-ros2/concepts/nodes-topics-services.md) - Understanding ROS 2 communication for RL systems
- [Simulation Integration](../../module-1-ros2/tutorials/python-basics.md) - Using ROS 2 with simulation environments
- [Digital Twin RL](../../module-2-digital-twin/integration/ros-gazebo.md) - Reinforcement learning in simulation environments
- [VLA Cognitive Control](../../module-4-vla/action-planning/llm-planning.md) - Integrating RL with cognitive planning systems