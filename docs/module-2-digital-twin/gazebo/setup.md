# Gazebo Setup for Humanoid Robotics

## Overview

This section covers the installation and configuration of Gazebo for humanoid robotics simulation. Gazebo provides realistic physics simulation and rendering capabilities essential for testing humanoid robot behaviors in a safe virtual environment.

## Prerequisites

Before installing Gazebo, ensure you have:
- Ubuntu 22.04 LTS (recommended) or equivalent Linux distribution
- ROS 2 Humble Hawksbill installed
- At least 8GB RAM and a dedicated GPU for optimal performance
- Sufficient disk space (5GB+ recommended)

## Installing Gazebo Garden

ROS 2 Humble officially supports Gazebo Garden (formerly Ignition Gazebo). Install it using:

```bash
sudo apt update
sudo apt install gazebo
```

Alternatively, you can install specific Garden components:

```bash
sudo apt install gz-garden
```

## Verifying Installation

Test your Gazebo installation:

```bash
gz sim
```

This should open the Gazebo graphical interface.

## Configuring Gazebo for Humanoid Robots

### Environment Variables

Add these to your `~/.bashrc` for optimal performance:

```bash
export GAZEBO_MODEL_PATH=$GAZEBO_MODEL_PATH:~/.gazebo/models:~/ros2_ws/src/my_humanoid_robot/models
export GAZEBO_RESOURCE_PATH=$GAZEBO_RESOURCE_PATH:~/ros2_ws/src/my_humanoid_robot/worlds
export GAZEBO_PLUGIN_PATH=$GAZEBO_PLUGIN_PATH:~/ros2_ws/install/lib
```

### Performance Optimization

For humanoid robotics simulation, consider these settings:

1. **Physics Engine**: Use DART (Dynamic Animation and Robotics Toolkit) for better humanoid stability:
   - Edit `~/.gazebo/config.yaml` or create a custom world file
   - Set physics engine to DART in your world files

2. **Real-time Factor**: Balance simulation speed with accuracy:
   ```xml
   <real_time_update_rate>1000</real_time_update_rate>
   <max_step_size>0.001</max_step_size>
   ```

## Basic Gazebo Concepts for Humanoids

### Worlds

World files define the environment for your simulation:

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="humanoid_world">
    <!-- Physics engine -->
    <physics type="dart">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>

    <!-- Include your humanoid robot -->
    <include>
      <uri>model://my_humanoid_robot</uri>
      <pose>0 0 1.0 0 0 0</pose>
    </include>

    <!-- Ground plane -->
    <include>
      <uri>model://ground_plane</uri>
    </include>

    <!-- Lighting -->
    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <attenuation>
        <range>1000</range>
        <constant>0.9</constant>
        <linear>0.01</linear>
        <quadratic>0.001</quadratic>
      </attenuation>
      <direction>-0.6 0.4 -0.8</direction>
    </light>
  </world>
</sdf>
```

### Models

Humanoid robot models should include:
- Proper joint limits for humanoid movement
- Appropriate inertial properties
- Collision and visual elements
- ROS 2 control interfaces

## Integration with ROS 2

### Gazebo ROS Packages

Install the necessary ROS 2 packages:

```bash
sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-gazebo-plugins
```

### Launching with ROS 2

Create a launch file to start Gazebo with your humanoid robot:

```python
# launch/humanoid_gazebo.launch.py
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    ld = LaunchDescription()

    # Declare arguments
    declared_arguments = [
        DeclareLaunchArgument(
            'world',
            default_value='empty',
            description='Choose one of the world files from `/gazebo_ros/worlds` directory'
        ),
    ]

    for declared_argument in declared_arguments:
        ld.add_action(declared_argument)

    # Gazebo launch
    gazebo = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', 'humanoid_robot',
            '-topic', 'robot_description',
            '-x', '0', '-y', '0', '-z', '1.0'
        ],
        output='screen'
    )

    ld.add_action(gazebo)
    return ld
```

## Troubleshooting Common Issues

### Performance Issues
- Reduce world complexity if simulation runs slowly
- Ensure your GPU drivers are properly installed
- Consider using CPU-based rendering if GPU acceleration fails

### Model Issues
- Verify URDF/SDF files are syntactically correct
- Check that all referenced meshes exist
- Ensure proper joint limits and safety controllers

## Navigation

- **Previous**: [Module 2 Overview](../overview)
- **Next**: [SDF/URDF Usage](./sdf-urdf)
- [Introduction](/)