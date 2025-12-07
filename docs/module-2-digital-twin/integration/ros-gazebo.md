# ROS-Gazebo Integration

## Overview

This section covers the integration between ROS 2 and Gazebo for humanoid robotics simulation. The integration enables bidirectional communication between the ROS 2 ecosystem and Gazebo's physics simulation capabilities.

## Architecture of ROS-Gazebo Integration

### Communication Layer

The ROS-Gazebo integration uses Gazebo's plugin system:

```
ROS 2 Nodes ←→ Gazebo ROS Plugins ←→ Gazebo Simulation ←→ Physics Engine
```

### Core Components

1. **Gazebo ROS PKGs**: Core ROS packages for Gazebo communication
2. **Gazebo Plugins**: C++ plugins that run within the Gazebo process
3. **ROS 2 Control**: For hardware interface and controller management
4. **TF2**: For coordinate frame transformations

## Installing Gazebo ROS Packages

### Required Packages

Install the essential Gazebo ROS packages:

```bash
sudo apt update
sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-gazebo-plugins
sudo apt install ros-humble-ros2-control ros-humble-ros2-controllers
sudo apt install ros-humble-gazebo-ros2-control
```

## Basic Integration Setup

### Launch File Example

Create a launch file to start Gazebo with your humanoid robot:

```python
# launch/humanoid_gazebo.launch.py
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node, SetParameter
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Declare launch arguments
    world_arg = DeclareLaunchArgument(
        'world',
        default_value='empty',
        description='Choose one of the world files from `/gazebo_ros/worlds` directory'
    )

    model_arg = DeclareLaunchArgument(
        'model',
        default_value='humanoid_robot',
        description='Robot model to spawn'
    )

    # Get paths
    gazebo_ros_package_dir = get_package_share_directory('gazebo_ros')
    robot_name = LaunchConfiguration('model')

    # Include Gazebo launch
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_package_dir, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={
            'world': PathJoinSubstitution([get_package_share_directory('my_humanoid_robot'), 'worlds', 'humanoid_world.sdf']),
        }.items()
    )

    # Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'publish_frequency': 50.0
        }]
    )

    # Spawn entity
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', robot_name,
            '-topic', 'robot_description',
            '-x', '0', '-y', '0', '-z', '1.0'
        ],
        output='screen'
    )

    return LaunchDescription([
        world_arg,
        model_arg,
        SetParameter(name='use_sim_time', value=True),
        gazebo,
        robot_state_publisher,
        spawn_entity
    ])
```

## Gazebo Plugins for Humanoid Robots

### ROS 2 Control Plugin

Add the ROS 2 Control plugin to your robot's URDF:

```xml
<!-- Gazebo plugin for ROS 2 control -->
<gazebo>
  <plugin filename="libgazebo_ros2_control.so" name="gazebo_ros2_control">
    <parameters>$(find my_humanoid_robot)/config/humanoid_controllers.yaml</parameters>
    <robot_namespace>/humanoid_robot</robot_namespace>
  </plugin>
</gazebo>
```

### Controller Configuration

Create a controller configuration file:

```yaml
# config/humanoid_controllers.yaml
controller_manager:
  ros__parameters:
    use_sim_time: true
    update_rate: 1000  # Hz

    joint_state_broadcaster:
      type: joint_state_broadcaster/JointStateBroadcaster

    left_leg_controller:
      type: position_controllers/JointGroupPositionController

    right_leg_controller:
      type: position_controllers/JointGroupPositionController

    left_arm_controller:
      type: position_controllers/JointGroupPositionController

    right_arm_controller:
      type: position_controllers/JointGroupPositionController

left_leg_controller:
  ros__parameters:
    joints:
      - left_hip_joint
      - left_knee_joint
      - left_ankle_joint

right_leg_controller:
  ros__parameters:
    joints:
      - right_hip_joint
      - right_knee_joint
      - right_ankle_joint

left_arm_controller:
  ros__parameters:
    joints:
      - left_shoulder_joint
      - left_elbow_joint

right_arm_controller:
  ros__parameters:
    joints:
      - right_shoulder_joint
      - right_elbow_joint
```

## Sensor Integration

### IMU Sensor Plugin

Add an IMU sensor to your humanoid robot:

```xml
<gazebo reference="torso">
  <sensor name="imu_sensor" type="imu">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <imu>
      <!-- IMU configuration with noise -->
      <angular_velocity>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>2e-4</stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>2e-4</stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>2e-4</stddev>
          </noise>
        </z>
      </angular_velocity>
      <linear_acceleration>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>1.7e-2</stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>1.7e-2</stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>1.7e-2</stddev>
          </noise>
        </z>
      </linear_acceleration>
    </imu>
    <plugin name="imu_plugin" filename="libgazebo_ros_imu_sensor.so">
      <ros>
        <namespace>/humanoid_robot</namespace>
        <remapping>~/out:=imu/data</remapping>
      </ros>
      <frame_name>torso_imu_frame</frame_name>
      <initial_orientation_as_reference>false</initial_orientation_as_reference>
    </plugin>
  </sensor>
</gazebo>
```

### Camera Sensor Plugin

Add a camera sensor to your humanoid robot:

```xml
<gazebo reference="head">
  <sensor name="camera" type="camera">
    <always_on>true</always_on>
    <update_rate>30</update_rate>
    <camera name="head_camera">
      <horizontal_fov>1.047</horizontal_fov> <!-- 60 degrees -->
      <image>
        <width>640</width>
        <height>480</height>
        <format>R8G8B8</format>
      </image>
      <clip>
        <near>0.1</near>
        <far>10.0</far>
      </clip>
    </camera>
    <plugin name="camera_controller" filename="libgazebo_ros_camera.so">
      <ros>
        <namespace>/humanoid_robot</namespace>
        <remapping>image_raw:=camera/image_raw</remapping>
        <remapping>camera_info:=camera/camera_info</remapping>
      </ros>
      <frame_name>head_camera_optical_frame</frame_name>
      <hack_baseline>0.07</hack_baseline>
    </plugin>
  </sensor>
</gazebo>
```

## Controlling Humanoid Robots in Simulation

### Joint Control Node

```python
#!/usr/bin/env python3
# humanoid_controller.py

import rclpy
from rclpy.node import Node
from builtin_interfaces.msg import Duration
from controller_manager_msgs.srv import SwitchController
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from std_msgs.msg import Float64MultiArray
import time
import math


class HumanoidController(Node):
    def __init__(self):
        super().__init__('humanoid_controller')

        # Publishers for joint trajectory commands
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

        self.left_arm_pub = self.create_publisher(
            JointTrajectory,
            '/left_arm_controller/joint_trajectory',
            10
        )

        self.right_arm_pub = self.create_publisher(
            JointTrajectory,
            '/right_arm_controller/joint_trajectory',
            10
        )

        # Timer for sending commands
        self.timer = self.create_timer(0.05, self.send_trajectory)  # 20Hz

        self.time_step = 0.0
        self.get_logger().info('Humanoid Controller Started!')

    def send_trajectory(self):
        """Send coordinated trajectory commands to humanoid joints"""
        self.time_step += 0.05

        # Create walking pattern for legs
        self.send_leg_trajectory('left')
        self.send_leg_trajectory('right', phase_offset=math.pi)
        self.send_arm_trajectory('left')
        self.send_arm_trajectory('right')

    def send_leg_trajectory(self, side, phase_offset=0.0):
        """Send trajectory for leg joints"""
        msg = JointTrajectory()
        msg.joint_names = [
            f'{side}_hip_joint',
            f'{side}_knee_joint',
            f'{side}_ankle_joint'
        ]

        point = JointTrajectoryPoint()

        # Generate walking pattern using sinusoidal functions
        t = self.time_step + phase_offset

        # Hip joint (controls forward movement)
        hip_pos = 0.1 * math.sin(t)
        # Knee joint (controls leg bending)
        knee_pos = 0.2 * max(0, math.sin(t))
        # Ankle joint (controls balance)
        ankle_pos = 0.05 * math.sin(2 * t)

        point.positions = [hip_pos, knee_pos, ankle_pos]
        point.velocities = [0.0] * len(point.positions)
        point.accelerations = [0.0] * len(point.positions)
        point.time_from_start = Duration(sec=0, nanosec=50000000)  # 0.05 seconds

        msg.points = [point]

        if side == 'left':
            self.left_leg_pub.publish(msg)
        else:
            self.right_leg_pub.publish(msg)

    def send_arm_trajectory(self, side):
        """Send trajectory for arm joints"""
        msg = JointTrajectory()
        msg.joint_names = [
            f'{side}_shoulder_joint',
            f'{side}_elbow_joint'
        ]

        point = JointTrajectoryPoint()

        # Generate arm swinging pattern coordinated with leg movement
        t = self.time_step

        # Shoulder and elbow positions for natural arm swing
        shoulder_pos = 0.2 * math.sin(t + math.pi)  # Opposite phase to legs
        elbow_pos = 0.1 * math.sin(2 * t)

        point.positions = [shoulder_pos, elbow_pos]
        point.velocities = [0.0] * len(point.positions)
        point.accelerations = [0.0] * len(point.positions)
        point.time_from_start = Duration(sec=0, nanosec=50000000)

        msg.points = [point]

        if side == 'left':
            self.left_arm_pub.publish(msg)
        else:
            self.right_arm_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)

    controller = HumanoidController()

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

## Simulation Optimization for Humanoids

### Physics Configuration

For stable humanoid simulation, configure the physics engine properly:

```xml
<!-- In your world file -->
<physics type="dart">
  <max_step_size>0.001</max_step_size>  <!-- 1ms time step for stability -->
  <real_time_factor>1.0</real_time_factor>
  <real_time_update_rate>1000</real_time_update_rate>
  <dart>
    <solver>
      <solver_type>PGS</solver_type>  <!-- Projected Gauss-Seidel for humanoid stability -->
      <iters>100</iters>
      <tolerance>0.001</tolerance>
    </solver>
    <collision_detector>bullet</collision_detector>
  </dart>
</physics>
```

### Joint Configuration for Humanoids

Proper joint limits and safety controllers are essential:

```xml
<!-- Hip joint with humanoid-appropriate limits -->
<joint name="left_hip_joint" type="revolute">
  <parent link="torso"/>
  <child link="left_thigh"/>
  <origin xyz="0 -0.1 -0.1" rpy="0 0 0"/>
  <axis xyz="0 0 1"/>
  <limit lower="-1.0" upper="1.0" effort="300" velocity="2.0"/>
  <dynamics damping="5.0" friction="1.0"/>
</joint>

<!-- Knee joint with appropriate limits -->
<joint name="left_knee_joint" type="revolute">
  <parent link="left_thigh"/>
  <child link="left_shin"/>
  <origin xyz="0 0 -0.5" rpy="0 0 0"/>
  <axis xyz="0 1 0"/>
  <limit lower="0" upper="2.3" effort="300" velocity="2.0"/>  <!-- Human knee extension limit -->
  <dynamics damping="5.0" friction="1.0"/>
</joint>
```

## Debugging and Visualization

### TF Tree Visualization

Monitor your robot's TF tree in simulation:

```bash
# Visualize the TF tree
ros2 run tf2_tools view_frames

# Echo TF transforms
ros2 run tf2_ros tf2_echo torso head
```

### Sensor Data Visualization

Visualize sensor data in RViz2:

```bash
# Launch RViz2 with appropriate configuration
ros2 run rviz2 rviz2 -d $(ros2 pkg prefix my_humanoid_robot)/share/my_humanoid_robot/rviz/humanoid_sim.rviz
```

## Performance Considerations

### Simulation Speed

Balance simulation accuracy with performance:

- **High accuracy**: 1ms time step, high solver iterations
- **Real-time performance**: 2-5ms time step, moderate solver settings
- **Fast simulation**: 10ms+ time step, lower solver settings

### Model Complexity

For humanoid robots with many degrees of freedom:

1. Simplify collision geometries (use boxes/cylinders instead of meshes)
2. Use compound shapes for complex links
3. Implement level-of-detail (LOD) for complex models
4. Consider using fixed joints where appropriate

## Common Issues and Solutions

### Instability in Simulation

- **Cause**: Improper mass/inertia values
- **Solution**: Verify that inertial parameters are physically realistic

### Joint Limit Violations

- **Cause**: Aggressive control commands
- **Solution**: Implement joint limit checking in controllers

### Communication Delays

- **Cause**: Network latency or heavy computational load
- **Solution**: Optimize update rates and computational complexity

## Navigation

- **Previous**: [ROS-Unity Integration](../unity/ros-integration)
- **Next**: [Environment Building](./environment-building)
- [Introduction](/)