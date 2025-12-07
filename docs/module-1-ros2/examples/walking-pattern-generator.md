# Walking Pattern Generator Example

## Overview

This example demonstrates generating walking patterns for humanoid robots using ROS 2. It shows how to create periodic trajectories that can be used for bipedal locomotion.

## Complete Example

```python
#!/usr/bin/env python3
# walking_pattern_generator.py

import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from std_msgs.msg import Float32
import time
import math
import numpy as np


class WalkingPatternGenerator(Node):
    def __init__(self):
        super().__init__('walking_pattern_generator')

        # Publisher for left and right leg trajectories
        self.left_leg_pub = self.create_publisher(
            JointTrajectory,
            '/left_leg_controller/joint_trajectory',
            10
        )

        self.right_leg_pub = self.create_publisher(
            JointTrajectory,
            '/right_leg_controller/joint_trajectory',
            10
        )

        # Publisher for walking speed
        self.speed_pub = self.create_publisher(Float32, '/walking_speed', 10)

        # Timer to generate walking patterns
        self.timer = self.create_timer(0.1, self.generate_walking_pattern)  # 10Hz

        self.step_phase = 0.0
        self.walking_speed = 0.5  # m/s

        self.get_logger().info('Walking Pattern Generator Node Started!')

    def generate_walking_pattern(self):
        """Generate walking pattern based on current phase"""
        # Update step phase
        self.step_phase += 0.05 * self.walking_speed  # Adjust step based on speed
        if self.step_phase >= 2 * math.pi:
            self.step_phase = 0.0

        # Generate trajectories for both legs
        left_traj = self.create_leg_trajectory('left', self.step_phase)
        right_traj = self.create_leg_trajectory('right', self.step_phase + math.pi)  # Phase shifted

        # Publish trajectories
        self.left_leg_pub.publish(left_traj)
        self.right_leg_pub.publish(right_traj)

        # Publish current walking speed
        speed_msg = Float32()
        speed_msg.data = self.walking_speed
        self.speed_pub.publish(speed_msg)

        self.get_logger().info(f'Published walking pattern - Phase: {self.step_phase:.2f}')

    def create_leg_trajectory(self, leg_side, phase):
        """Create a trajectory for a leg based on the walking phase"""
        trajectory_msg = JointTrajectory()

        if leg_side == 'left':
            trajectory_msg.joint_names = [
                'left_hip_joint', 'left_knee_joint', 'left_ankle_joint',
                'left_hip_roll', 'left_hip_yaw', 'left_ankle_roll'
            ]
        else:  # right leg
            trajectory_msg.joint_names = [
                'right_hip_joint', 'right_knee_joint', 'right_ankle_joint',
                'right_hip_roll', 'right_hip_yaw', 'right_ankle_roll'
            ]

        point = JointTrajectoryPoint()

        # Generate walking pattern using sinusoidal functions
        # This is a simplified model - real walking patterns are more complex
        t = phase

        # Hip joint (controls forward movement)
        hip_pos = 0.1 * math.sin(t)  # Small forward/back motion

        # Knee joint (controls leg bending)
        knee_pos = 0.2 * max(0, math.sin(t))  # Only bend during swing phase

        # Ankle joint (controls balance)
        ankle_pos = 0.05 * math.sin(2 * t)  # Ankle adjustment

        # Roll, yaw, pitch adjustments for balance
        hip_roll = 0.02 * math.sin(t + math.pi/2)  # Hip roll for balance
        hip_yaw = 0.0  # Keep legs parallel
        ankle_roll = 0.01 * math.sin(t + math.pi/2)  # Ankle roll for balance

        point.positions = [hip_pos, knee_pos, ankle_pos, hip_roll, hip_yaw, ankle_roll]
        point.velocities = [0.0] * len(point.positions)  # Simplified
        point.accelerations = [0.0] * len(point.positions)  # Simplified

        point.time_from_start.sec = 0
        point.time_from_start.nanosec = 100000000  # 0.1 seconds

        trajectory_msg.points = [point]
        return trajectory_msg


def main(args=None):
    rclpy.init(args=args)

    walking_generator = WalkingPatternGenerator()

    try:
        rclpy.spin(walking_generator)
    except KeyboardInterrupt:
        pass
    finally:
        walking_generator.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Package Configuration

For this example, you'll need to add it to your package configuration:

### setup.py (add to entry_points)

```python
entry_points={
    'console_scripts': [
        'hello_world_node = hello_world_package.hello_world_node:main',
        'move_arm_control = hello_world_package.move_arm_control:main',
        'walking_pattern_generator = hello_world_package.walking_pattern_generator:main',
    ],
},
```

## Running the Example

1. Save the code as `walking_pattern_generator.py` in your package
2. Update your package configuration to include this new executable
3. Build the package: `colcon build --packages-select hello_world_package`
4. Source the workspace: `source install/setup.bash`
5. Run the node: `ros2 run hello_world_package walking_pattern_generator`

## Expected Behavior

The node will generate periodic trajectories that simulate walking patterns for a humanoid robot. The trajectories follow sinusoidal patterns that mimic the basic motion of walking, with phase shifts between the left and right legs.

## Advanced Walking Patterns

For more realistic walking, you would typically:

1. Use inverse kinematics to calculate joint angles from foot positions
2. Implement ZMP (Zero Moment Point) control for balance
3. Include feedback from IMU sensors for dynamic balance adjustment
4. Use pre-computed walking patterns from motion capture data

## Navigation

- **Previous**: [Move Arm Control](./move-arm-control)
- [Introduction](/)
- [Module 2: The Digital Twin](../../module-2-digital-twin/overview)