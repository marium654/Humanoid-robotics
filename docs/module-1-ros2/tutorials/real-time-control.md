# Real-time Control Concepts

## Overview

This section covers real-time control concepts essential for humanoid robotics, including control theory, timing constraints, and ROS 2's capabilities for real-time systems.

## Real-time Systems in Robotics

Real-time systems in robotics must meet strict timing constraints:

- **Hard real-time**: Missing a deadline is considered a system failure
- **Soft real-time**: Missing a deadline degrades performance but doesn't cause failure
- **Firm real-time**: Late results are useless but don't cause system failure

## Control Loop Timing

For humanoid robots, typical control loop frequencies:

- **High-level planning**: 1-10 Hz (path planning, behavior selection)
- **Motion control**: 50-200 Hz (trajectory following)
- **Joint control**: 100-1000 Hz (torque/position control)
- **Sensor fusion**: 100-1000 Hz (IMU, force/torque sensors)

## ROS 2 and Real-time

ROS 2 provides several features for real-time systems:

### Quality of Service (QoS) Settings

For real-time communication, use appropriate QoS settings:

```python
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy

# For time-critical messages
qos_profile = QoSProfile(
    depth=1,  # Only keep the latest message
    reliability=QoSReliabilityPolicy.RELIABLE,  # Ensure delivery
    history=QoSHistoryPolicy.KEEP_LAST  # Keep only specified number of messages
)
```

### Real-time Scheduling

For real-time nodes, consider:

- Using real-time capable operating systems
- Setting appropriate process priorities
- Minimizing memory allocation during control loops
- Using lock-free data structures where possible

## Control Architecture for Humanoids

### Hierarchical Control

Humanoid robots typically use a hierarchical control architecture:

```
High-level Planner (1-10 Hz)
    ↓
Trajectory Generator (50-100 Hz)
    ↓
Low-level Controller (200-1000 Hz)
```

### Joint-Level Control

For each joint, common control approaches:

- **Position control**: Command desired joint positions
- **Velocity control**: Command desired joint velocities
- **Torque control**: Command desired joint torques
- **Impedance control**: Control apparent stiffness and damping

## Implementation Example

Here's a basic example of a real-time control node:

```python
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy
from sensor_msgs.msg import JointState
from control_msgs.msg import JointTrajectoryControllerState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
import time

class RealTimeController(Node):
    def __init__(self):
        super().__init__('real_time_controller')

        # Create QoS profile for real-time communication
        qos_profile = QoSProfile(
            depth=1,
            reliability=QoSReliabilityPolicy.RELIABLE,
            history=QoSHistoryPolicy.KEEP_LAST
        )

        # Publishers and subscribers with real-time QoS
        self.joint_state_sub = self.create_subscription(
            JointState,
            'joint_states',
            self.joint_state_callback,
            qos_profile
        )

        self.command_pub = self.create_publisher(
            JointTrajectory,
            'joint_group_position_controller/command',
            qos_profile
        )

        # Control timer - runs at 200 Hz
        self.control_timer = self.create_timer(0.005, self.control_loop)

        # Initialize control variables
        self.current_positions = {}
        self.desired_positions = {}

    def joint_state_callback(self, msg):
        """Callback for joint state messages"""
        for i, name in enumerate(msg.name):
            self.current_positions[name] = msg.position[i]

    def control_loop(self):
        """Main control loop running at 200 Hz"""
        # Get current time
        current_time = self.get_clock().now()

        # Compute control commands (simplified example)
        for joint_name in self.current_positions:
            # Simple PD control
            error = self.desired_positions.get(joint_name, 0.0) - self.current_positions[joint_name]
            control_cmd = 100.0 * error  # Simplified control law

            # Publish command
            self.publish_command(joint_name, control_cmd)

    def publish_command(self, joint_name, command):
        """Publish joint commands"""
        traj = JointTrajectory()
        traj.joint_names = [joint_name]

        point = JointTrajectoryPoint()
        point.positions = [command]
        point.time_from_start.sec = 0
        point.time_from_start.nanosec = 5000000  # 5ms

        traj.points = [point]
        self.command_pub.publish(traj)

def main(args=None):
    rclpy.init(args=args)
    controller = RealTimeController()

    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        pass
    finally:
        controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Performance Considerations

For real-time performance in ROS 2:

1. **Minimize message copying**: Use move semantics where possible
2. **Reduce memory allocation**: Pre-allocate buffers and reuse them
3. **Use appropriate middleware**: Configure DDS for low latency
4. **Monitor CPU usage**: Ensure sufficient headroom for control loops
5. **Consider threading**: Use multi-threaded executors when appropriate

## Navigation

- **Previous**: [Python Basics](./python-basics)
- **Next**: [Hello World Node Example](../examples/hello-world-node)
- [Introduction](/)