# SDF/URDF Usage in Gazebo

## Overview

This section explains how to use SDF (Simulation Description Format) and URDF (Unified Robot Description Format) in Gazebo for humanoid robot simulation. Both formats describe robot models, but they have different strengths and use cases.

## URDF vs SDF

### URDF (Unified Robot Description Format)
- **Primary use**: ROS robot description
- **Strengths**: Simple, widely adopted in ROS ecosystem
- **Limitations**: Limited simulation features

### SDF (Simulation Description Format)
- **Primary use**: Gazebo simulation
- **Strengths**: Rich simulation features, physics properties
- **Limitations**: More complex, Gazebo-specific

## Converting URDF to SDF

Gazebo can directly load URDF files, but sometimes you need to convert to SDF for advanced features:

```bash
# Convert URDF to SDF
gz sdf -p /path/to/robot.urdf > robot.sdf
```

## Humanoid-Specific Considerations

### Joint Limits for Humanoid Robots

When defining joints for humanoid robots, consider realistic human-like ranges:

```xml
<!-- Hip joint with realistic limits -->
<joint name="left_hip_joint" type="revolute">
  <parent link="torso"/>
  <child link="left_thigh"/>
  <origin xyz="0 -0.1 -0.1" rpy="0 0 0"/>
  <axis xyz="0 0 1"/>
  <limit lower="-1.0" upper="1.0" effort="300" velocity="2.0"/>
  <dynamics damping="1.0" friction="0.1"/>
</joint>

<!-- Knee joint with appropriate limits -->
<joint name="left_knee_joint" type="revolute">
  <parent link="left_thigh"/>
  <child link="left_shin"/>
  <origin xyz="0 0 -0.5" rpy="0 0 0"/>
  <axis xyz="0 1 0"/>
  <limit lower="0" upper="2.3" effort="300" velocity="2.0"/>
  <dynamics damping="1.0" friction="0.1"/>
</joint>
```

### Inertial Properties for Humanoid Robots

Proper inertial properties are crucial for stable humanoid simulation:

```xml
<link name="torso">
  <inertial>
    <!-- Mass based on approximate human torso weight -->
    <mass value="15.0"/>
    <!-- Inertia tensor for a humanoid torso -->
    <inertia
      ixx="0.5" ixy="0.0" ixz="0.0"
      iyy="0.3" iyz="0.0"
      izz="0.4"/>
  </inertial>
  <visual>
    <geometry>
      <box size="0.3 0.25 0.5"/>
    </geometry>
    <material name="light_grey">
      <color rgba="0.7 0.7 0.7 1.0"/>
    </material>
  </visual>
  <collision>
    <geometry>
      <box size="0.3 0.25 0.5"/>
    </geometry>
  </collision>
</link>
```

## Gazebo-Specific Extensions in URDF

You can add Gazebo-specific tags to URDF files:

```xml
<!-- Gazebo material definition -->
<gazebo reference="torso">
  <material>Gazebo/Grey</material>
  <mu1>0.9</mu1>
  <mu2>0.9</mu2>
  <kp>1000000.0</kp>
  <kd>100.0</kd>
</gazebo>

<!-- Gazebo plugin for ROS 2 control -->
<gazebo>
  <plugin filename="libgazebo_ros2_control.so" name="gazebo_ros2_control">
    <parameters>$(find my_humanoid_robot)/config/humanoid_controllers.yaml</parameters>
  </plugin>
</gazebo>
```

## Complete Humanoid Robot Example

Here's a simplified humanoid robot model that works well in Gazebo:

```xml
<?xml version="1.0"?>
<robot name="simple_humanoid" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <!-- Base link -->
  <link name="base_link">
    <inertial>
      <mass value="0.001"/>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <inertia ixx="0.0001" ixy="0" ixz="0" iyy="0.0001" iyz="0" izz="0.0001"/>
    </inertial>
  </link>

  <!-- Torso -->
  <link name="torso">
    <inertial>
      <mass value="15.0"/>
      <origin xyz="0 0 0.25" rpy="0 0 0"/>
      <inertia ixx="0.5" ixy="0.0" ixz="0.0" iyy="0.3" iyz="0.0" izz="0.4"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0.25" rpy="0 0 0"/>
      <geometry>
        <box size="0.3 0.25 0.5"/>
      </geometry>
      <material name="grey">
        <color rgba="0.5 0.5 0.5 1.0"/>
      </material>
    </visual>
    <collision>
      <origin xyz="0 0 0.25" rpy="0 0 0"/>
      <geometry>
        <box size="0.3 0.25 0.5"/>
      </geometry>
    </collision>
  </link>

  <!-- Joint connecting base to torso -->
  <joint name="base_to_torso" type="fixed">
    <parent link="base_link"/>
    <child link="torso"/>
    <origin xyz="0 0 0.1" rpy="0 0 0"/>
  </joint>

  <!-- Head -->
  <link name="head">
    <inertial>
      <mass value="2.0"/>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <inertia ixx="0.01" ixy="0.0" ixz="0.0" iyy="0.01" iyz="0.0" izz="0.01"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <sphere radius="0.1"/>
      </geometry>
      <material name="skin">
        <color rgba="0.8 0.6 0.4 1.0"/>
      </material>
    </visual>
    <collision>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <sphere radius="0.1"/>
      </geometry>
    </collision>
  </link>

  <joint name="torso_to_head" type="revolute">
    <parent link="torso"/>
    <child link="head"/>
    <origin xyz="0 0 0.5" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-0.5" upper="0.5" effort="50" velocity="2.0"/>
  </joint>

  <!-- Gazebo-specific extensions -->
  <gazebo reference="torso">
    <material>Gazebo/Grey</material>
  </gazebo>

  <gazebo reference="head">
    <material>Gazebo/Blue</material>
  </gazebo>

  <!-- Gazebo plugin for ROS 2 control -->
  <gazebo>
    <plugin name="gazebo_ros_control" filename="libgazebo_ros2_control.so">
      <robotNamespace>/humanoid_robot</robotNamespace>
      <robotSimType>gazebo_ros_control/DefaultRobotHWSim</robotSimType>
    </plugin>
  </gazebo>
</robot>
```

## Best Practices for Humanoid Simulation

### 1. Stability
- Use appropriate damping values for joints
- Ensure realistic inertial properties
- Consider using the DART physics engine for humanoid robots

### 2. Performance
- Simplify collision geometries where possible
- Use compound shapes instead of mesh collisions when feasible
- Optimize visual geometries separately from collision geometries

### 3. Realism
- Use realistic joint limits based on human anatomy
- Implement proper safety controllers
- Consider adding sensor noise to mimic real-world conditions

## Navigation

- **Previous**: [Gazebo Setup](./setup)
- **Next**: [Sensor Simulation](./sensor-simulation)
- [Introduction](/)