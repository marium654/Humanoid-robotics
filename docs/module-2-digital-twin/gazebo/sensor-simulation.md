# Sensor Simulation in Gazebo

## Overview

This section covers sensor simulation in Gazebo for humanoid robots, including cameras, IMUs, force/torque sensors, and other sensors essential for humanoid robot perception and control.

## Types of Sensors for Humanoid Robots

### Vision Sensors
- **Cameras**: RGB, depth, stereo cameras for perception
- **LIDAR**: For environment mapping and obstacle detection
- **IMU**: Inertial measurement units for balance and orientation

### Proprioceptive Sensors
- **Force/Torque sensors**: In joints for contact detection
- **Joint position/velocity sensors**: For feedback control
- **Contact sensors**: For ground contact detection

## Camera Simulation

### RGB Camera

Add an RGB camera to your humanoid robot's head:

```xml
<!-- Add to your URDF/SDF -->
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
      <frame_name>head_camera_optical_frame</frame_name>
      <topic_name>camera/image_raw</topic_name>
      <hack_baseline>0.07</hack_baseline>
      <distortion_k1>0.0</distortion_k1>
      <distortion_k2>0.0</distortion_k2>
      <distortion_k3>0.0</distortion_k3>
      <distortion_t1>0.0</distortion_t1>
      <distortion_t2>0.0</distortion_t2>
    </plugin>
  </sensor>
</gazebo>
```

### Depth Camera

Add a depth camera for 3D perception:

```xml
<gazebo reference="head">
  <sensor name="depth_camera" type="depth">
    <always_on>true</always_on>
    <update_rate>30</update_rate>
    <camera name="head_depth_camera">
      <horizontal_fov>1.047</horizontal_fov>
      <image>
        <width>640</width>
        <height>480</height>
        <format>R8G8B8</format>
      </image>
      <clip>
        <near>0.1</near>
        <far>10.0</far>
      </clip>
      <noise>
        <type>gaussian</type>
        <mean>0.0</mean>
        <stddev>0.1</stddev>
      </noise>
    </camera>
    <plugin name="depth_camera_controller" filename="libgazebo_ros_openni_kinect.so">
      <baseline>0.2</baseline>
      <always_on>true</always_on>
      <update_rate>30</update_rate>
      <camera_name>head_depth_camera</camera_name>
      <image_topic_name>rgb/image_raw</image_topic_name>
      <depth_image_topic_name>depth/image_raw</depth_image_topic_name>
      <point_cloud_topic_name>depth/points</point_cloud_topic_name>
      <camera_info_topic_name>rgb/camera_info</camera_info_topic_name>
      <depth_image_camera_info_topic_name>depth/camera_info</depth_image_camera_info_topic_name>
      <frame_name>head_depth_camera_optical_frame</frame_name>
      <point_cloud_cropped_region_only>true</point_cloud_cropped_region_only>
    </plugin>
  </sensor>
</gazebo>
```

## IMU Simulation

Add an IMU to your humanoid robot for balance and orientation:

```xml
<gazebo reference="torso">
  <sensor name="imu_sensor" type="imu">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <imu>
      <angular_velocity>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>2e-4</stddev>
            <bias_mean>0.0000075</bias_mean>
            <bias_stddev>0.0000008</bias_stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>2e-4</stddev>
            <bias_mean>0.0000075</bias_mean>
            <bias_stddev>0.0000008</bias_stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>2e-4</stddev>
            <bias_mean>0.0000075</bias_mean>
            <bias_stddev>0.0000008</bias_stddev>
          </noise>
        </z>
      </angular_velocity>
      <linear_acceleration>
        <x>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>1.7e-2</stddev>
            <bias_mean>0.1</bias_mean>
            <bias_stddev>0.001</bias_stddev>
          </noise>
        </x>
        <y>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>1.7e-2</stddev>
            <bias_mean>0.1</bias_mean>
            <bias_stddev>0.001</bias_stddev>
          </noise>
        </y>
        <z>
          <noise type="gaussian">
            <mean>0.0</mean>
            <stddev>1.7e-2</stddev>
            <bias_mean>0.1</bias_mean>
            <bias_stddev>0.001</bias_stddev>
          </noise>
        </z>
      </linear_acceleration>
    </imu>
    <plugin name="imu_plugin" filename="libgazebo_ros_imu.so">
      <frame_name>torso_imu_frame</frame_name>
      <topic_name>imu/data</topic_name>
      <serviceName>imu/service</serviceName>
      <gaussianNoise>0.01745</gaussianNoise>
      <updateRateHZ>100.0</updateRateHZ>
    </plugin>
  </sensor>
</gazebo>
```

## Force/Torque Sensors

Add force/torque sensors to joints for contact detection:

```xml
<gazebo reference="left_ankle_joint">
  <sensor name="left_ankle_ft_sensor" type="force_torque">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <force_torque>
      <frame>child</frame>
      <measure_direction>child_to_parent</measure_direction>
    </force_torque>
  </sensor>
</gazebo>
```

## Contact Sensors

Add contact sensors to feet for ground contact detection:

```xml
<gazebo reference="left_foot">
  <sensor name="left_foot_contact" type="contact">
    <always_on>true</always_on>
    <update_rate>1000</update_rate>
    <contact>
      <collision>left_foot_collision</collision>
    </contact>
    <plugin name="left_foot_contact_plugin" filename="libgazebo_ros_bumper.so">
      <frame_name>left_foot</frame_name>
      <topic_name>left_foot_contact</topic_name>
    </plugin>
  </sensor>
</gazebo>
```

## Sensor Integration with ROS 2

### Sensor Message Types

Gazebo sensors publish to ROS 2 topics using standard message types:

- **Camera**: `sensor_msgs/msg/Image`
- **Depth**: `sensor_msgs/msg/Image` (depth) and `sensor_msgs/msg/PointCloud2`
- **IMU**: `sensor_msgs/msg/Imu`
- **Force/Torque**: `geometry_msgs/msg/WrenchStamped`
- **Contact**: `sensor_msgs/msg/Contacts`

### Example Sensor Processing Node

```python
# sensor_processor.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, Imu, PointCloud2
from cv_bridge import CvBridge
import numpy as np

class SensorProcessor(Node):
    def __init__(self):
        super().__init__('sensor_processor')

        # Initialize bridge for image processing
        self.bridge = CvBridge()

        # Subscribe to sensor topics
        self.imu_sub = self.create_subscription(
            Imu, 'imu/data', self.imu_callback, 10)

        self.camera_sub = self.create_subscription(
            Image, 'camera/image_raw', self.camera_callback, 10)

        self.depth_sub = self.create_subscription(
            PointCloud2, 'depth/points', self.depth_callback, 10)

        self.get_logger().info('Sensor Processor Node Started')

    def imu_callback(self, msg):
        """Process IMU data for balance control"""
        orientation = [msg.orientation.x, msg.orientation.y,
                      msg.orientation.z, msg.orientation.w]
        angular_velocity = [msg.angular_velocity.x, msg.angular_velocity.y,
                           msg.angular_velocity.z]
        linear_acceleration = [msg.linear_acceleration.x,
                              msg.linear_acceleration.y,
                              msg.linear_acceleration.z]

        # Process for humanoid balance control
        self.get_logger().info(f'IMU Orientation: {orientation[:2]}...')

    def camera_callback(self, msg):
        """Process camera data for perception"""
        cv_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        # Process image for humanoid perception tasks
        self.get_logger().info(f'Camera image received: {cv_image.shape}')

    def depth_callback(self, msg):
        """Process depth data for navigation"""
        # Process point cloud for environment understanding
        self.get_logger().info(f'Depth point cloud: {msg.height}x{msg.width}')

def main(args=None):
    rclpy.init(args=args)
    sensor_processor = SensorProcessor()

    try:
        rclpy.spin(sensor_processor)
    except KeyboardInterrupt:
        pass
    finally:
        sensor_processor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Sensor Fusion for Humanoid Robots

For humanoid robots, sensor fusion is critical for stable locomotion:

```python
# sensor_fusion.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu
from geometry_msgs.msg import Vector3
from tf2_ros import TransformBroadcaster
import numpy as np
from scipy.spatial.transform import Rotation as R

class SensorFusionNode(Node):
    def __init__(self):
        super().__init__('sensor_fusion')

        # Subscribe to IMU data
        self.imu_sub = self.create_subscription(
            Imu, 'imu/data', self.imu_callback, 10)

        # Publisher for fused state
        self.state_pub = self.create_publisher(
            Vector3, 'robot_state', 10)

        # Initialize state variables
        self.orientation = np.array([0.0, 0.0, 0.0, 1.0])  # quaternion
        self.angular_velocity = np.array([0.0, 0.0, 0.0])
        self.linear_acceleration = np.array([0.0, 0.0, 0.0])

        # Timer for state publishing
        self.timer = self.create_timer(0.01, self.publish_state)  # 100Hz

        self.get_logger().info('Sensor Fusion Node Started')

    def imu_callback(self, msg):
        """Update internal state with IMU data"""
        # Update orientation (simplified - in practice, use proper integration)
        self.orientation = np.array([
            msg.orientation.x,
            msg.orientation.y,
            msg.orientation.z,
            msg.orientation.w
        ])

        self.angular_velocity = np.array([
            msg.angular_velocity.x,
            msg.angular_velocity.y,
            msg.angular_velocity.z
        ])

        self.linear_acceleration = np.array([
            msg.linear_acceleration.x,
            msg.linear_acceleration.y,
            msg.linear_acceleration.z
        ])

    def publish_state(self):
        """Publish fused robot state"""
        state_msg = Vector3()

        # Calculate roll, pitch, yaw from quaternion for humanoid control
        rot = R.from_quat(self.orientation)
        rpy = rot.as_euler('xyz')

        state_msg.x = rpy[0]  # roll
        state_msg.y = rpy[1]  # pitch
        state_msg.z = rpy[2]  # yaw

        self.state_pub.publish(state_msg)

def main(args=None):
    rclpy.init(args=args)
    sensor_fusion = SensorFusionNode()

    try:
        rclpy.spin(sensor_fusion)
    except KeyboardInterrupt:
        pass
    finally:
        sensor_fusion.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Best Practices for Sensor Simulation

### 1. Noise Modeling
- Add realistic noise to sensor data
- Calibrate noise parameters based on real sensors
- Test algorithms under noisy conditions

### 2. Update Rates
- Match simulation update rates to real hardware
- Balance accuracy with computational performance
- Consider the control loop requirements

### 3. Calibration
- Simulate sensor calibration procedures
- Account for mounting offsets and orientations
- Test with various calibration scenarios

## Navigation

- **Previous**: [SDF/URDF Usage](./sdf-urdf)
- **Next**: [Unity Setup](../unity/setup)
- [Introduction](/)