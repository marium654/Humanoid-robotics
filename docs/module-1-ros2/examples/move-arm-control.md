# Move Arm Control Example

## Overview

This example demonstrates controlling a robotic arm using ROS 2, which is a common task in humanoid robotics. It shows how to send joint position commands and handle feedback.

## Complete Example

```python
#!/usr/bin/env python3
# move_arm_control.py

import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from sensor_msgs.msg import JointState
import time
import math


class ArmController(Node):
    def __init__(self):
        super().__init__('arm_controller')

        # Publisher for joint trajectory commands
        self.trajectory_pub = self.create_publisher(
            JointTrajectory,
            '/arm_controller/joint_trajectory',
            10
        )

        # Subscriber for joint states
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        # Timer to send commands periodically
        self.timer = self.create_timer(5.0, self.send_arm_trajectory)

        self.joint_positions = {}
        self.arm_joint_names = ['shoulder_pan_joint', 'shoulder_lift_joint',
                               'elbow_joint', 'wrist_1_joint', 'wrist_2_joint', 'wrist_3_joint']

        self.get_logger().info('Arm Controller Node Started!')

    def joint_state_callback(self, msg):
        """Update current joint positions"""
        for i, name in enumerate(msg.name):
            if name in self.arm_joint_names:
                self.joint_positions[name] = msg.position[i]

    def send_arm_trajectory(self):
        """Send a trajectory command to move the arm"""
        trajectory_msg = JointTrajectory()
        trajectory_msg.joint_names = self.arm_joint_names

        # Create trajectory point
        point = JointTrajectoryPoint()

        # Set positions for a simple movement pattern
        # This could be replaced with inverse kinematics calculations
        point.positions = [
            math.sin(time.time() / 2.0),           # shoulder_pan_joint
            0.5 * math.sin(time.time() / 3.0),     # shoulder_lift_joint
            0.3 * math.sin(time.time() / 4.0),     # elbow_joint
            0.2 * math.sin(time.time() / 2.5),     # wrist_1_joint
            0.1 * math.sin(time.time() / 3.5),     # wrist_2_joint
            0.4 * math.sin(time.time() / 4.5)      # wrist_3_joint
        ]

        # Set velocities and accelerations (optional)
        point.velocities = [0.0] * len(point.positions)
        point.accelerations = [0.0] * len(point.positions)

        # Set timing
        point.time_from_start.sec = 2
        point.time_from_start.nanosec = 0

        trajectory_msg.points = [point]

        self.trajectory_pub.publish(trajectory_msg)
        self.get_logger().info(f'Published arm trajectory: {point.positions}')


def main(args=None):
    rclpy.init(args=args)

    arm_controller = ArmController()

    try:
        rclpy.spin(arm_controller)
    except KeyboardInterrupt:
        pass
    finally:
        arm_controller.destroy_node()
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
    ],
},
```

## Running the Example

1. Save the code as `move_arm_control.py` in your package
2. Update your package configuration to include this new executable
3. Build the package: `colcon build --packages-select hello_world_package`
4. Source the workspace: `source install/setup.bash`
5. Run the node: `ros2 run hello_world_package move_arm_control`

## Expected Behavior

The node will periodically send joint trajectory commands to move a robotic arm in a coordinated pattern. This simulates the kind of control needed for humanoid robot arms.

## Navigation

- **Previous**: [Hello World Node](./hello-world-node)
- [Introduction](/)
- [Module 2: The Digital Twin](../../module-2-digital-twin/overview)