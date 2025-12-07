# URDF for Humanoids

## Overview

URDF (Unified Robot Description Format) is an XML format used to describe robot models in ROS. This section focuses on using URDF specifically for humanoid robots.

## URDF Basics

URDF defines robot models through:

- **Links**: Rigid parts of the robot (e.g., torso, arms, legs)
- **Joints**: Connections between links (e.g., shoulder, knee)
- **Visual**: How the robot appears in simulation
- **Collision**: How the robot interacts with the environment
- **Inertial**: Mass properties for physics simulation

## Humanoid Robot Structure

A typical humanoid robot has:

- **Torso**: Main body with head attachment
- **Head**: Contains sensors (cameras, LIDAR)
- **Arms**: Shoulders, elbows, wrists, hands
- **Legs**: Hips, knees, ankles, feet
- **Actuators**: Motors controlling each joint

## URDF for Humanoid Robots

### Link Definition

```xml
<link name="torso">
  <visual>
    <geometry>
      <box size="0.2 0.1 0.5"/>
    </geometry>
  </visual>
  <collision>
    <geometry>
      <box size="0.2 0.1 0.5"/>
    </geometry>
  </collision>
  <inertial>
    <mass value="5.0"/>
    <inertia ixx="0.1" ixy="0.0" ixz="0.0" iyy="0.1" iyz="0.0" izz="0.1"/>
  </inertial>
</link>
```

### Joint Definition

```xml
<joint name="torso_head_joint" type="revolute">
  <parent link="torso"/>
  <child link="head"/>
  <origin xyz="0 0 0.5" rpy="0 0 0"/>
  <axis xyz="0 1 0"/>
  <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
</joint>
```

## Special Considerations for Humanoids

### Balance and Stability

Humanoid robots require special attention to:

- Center of mass positioning
- Foot design for stable standing
- Joint limits for natural movement

### Actuator Specifications

Each joint needs appropriate:

- Torque limits
- Velocity limits
- Control parameters

## Xacro for Complex Humanoids

For complex humanoid robots, Xacro (XML Macros) is often used to simplify URDF:

```xml
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="humanoid_robot">
  <xacro:property name="M_PI" value="3.1415926535897931" />

  <xacro:macro name="humanoid_arm" params="side">
    <!-- Define arm with left/right parameter -->
    <link name="${side}_shoulder">
      <!-- ... -->
    </link>
  </xacro:macro>

  <xacro:humanoid_arm side="left"/>
  <xacro:humanoid_arm side="right"/>
</robot>
```

## Validating URDF Syntax

To validate your URDF files for syntactic correctness, you can use the following tools:

### Using check_urdf

ROS provides a command-line tool to validate URDF files:

```bash
# Install the tool if not already installed
sudo apt install ros-humble-urdfdom-py

# Check a URDF file
check_urdf /path/to/your/robot.urdf
```

### Using xacro

If you're using Xacro (XML Macros) to generate your URDF:

```bash
# Convert xacro to URDF and check
ros2 run xacro xacro /path/to/your/robot.xacro > temp.urdf
check_urdf temp.urdf
```

### Common Validation Checks

When validating URDF for humanoid robots, ensure:

- All links have unique names
- All joints have unique names
- Joint parent and child links exist
- Joint limits are within physical constraints
- Mass values are positive
- Inertia tensors are physically valid
- Visual and collision geometries are properly defined

## Navigation

- **Previous**: [Nodes, Topics, Services](./nodes-topics-services)
- **Next**: [Tutorials](../tutorials/python-basics)
- [Introduction](/)