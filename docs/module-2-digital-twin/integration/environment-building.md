# Environment Building for Humanoid Simulation

## Overview

This section covers creating and configuring environments for humanoid robot simulation in Gazebo. Proper environment design is crucial for realistic humanoid robot testing and validation.

## Types of Environments for Humanoid Robots

### Indoor Environments
- **Homes**: Furniture, stairs, narrow passages
- **Offices**: Desks, chairs, doorways, elevators
- **Public spaces**: Hallways, counters, waiting areas

### Outdoor Environments
- **Urban**: Sidewalks, crosswalks, stairs, obstacles
- **Parks**: Uneven terrain, slopes, natural obstacles
- **Industrial**: Warehouses, loading docks, equipment areas

## Creating World Files

### Basic World Structure

A Gazebo world file defines the environment:

```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <world name="humanoid_test_world">
    <!-- Physics engine -->
    <physics type="dart">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
      <real_time_update_rate>1000</real_time_update_rate>
    </physics>

    <!-- Include models -->
    <include>
      <uri>model://ground_plane</uri>
    </include>

    <include>
      <uri>model://sun</uri>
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

    <!-- Your humanoid robot -->
    <include>
      <uri>model://my_humanoid_robot</uri>
      <pose>0 0 1.0 0 0 0</pose>
    </include>

    <!-- Environment objects -->
    <!-- Will be added below -->

  </world>
</sdf>
```

### Adding Obstacles and Furniture

```xml
<!-- Indoor environment with furniture -->
<include>
  <uri>model://table</uri>
  <pose>2 0 0 0 0 0</pose>
</include>

<include>
  <uri>model://chair</uri>
  <pose>2.5 -0.5 0 0 0 1.57</pose>
</include>

<include>
  <uri>model://cylinder</uri>
  <pose>4 0 0 0 0 0</pose>
  <box>
    <size>0.5 0.5 1.0</size>
  </box>
</include>

<!-- Custom obstacles for humanoid testing -->
<model name="narrow_passage">
  <pose>6 0 0 0 0 0</pose>
  <link name="link">
    <collision name="collision">
      <geometry>
        <box>
          <size>2 0.8 2</size>  <!-- Narrow enough for humanoid to squeeze through -->
        </box>
      </geometry>
    </collision>
    <visual name="visual">
      <geometry>
        <box>
          <size>2 0.8 2</size>
        </box>
      </geometry>
      <material>
        <ambient>0.7 0.7 0.7 1</ambient>
        <diffuse>0.7 0.7 0.7 1</diffuse>
      </material>
    </visual>
  </link>
</model>

<!-- Stairs for humanoid locomotion testing -->
<model name="stairs">
  <pose>8 0 0 0 0 0</pose>
  <link name="step_1">
    <collision name="collision_1">
      <geometry>
        <box>
          <size>2 1.0 0.2</size>
        </box>
      </geometry>
    </collision>
    <visual name="visual_1">
      <geometry>
        <box>
          <size>2 1.0 0.2</size>
        </box>
      </geometry>
    </visual>
  </link>
  <link name="step_2">
    <pose>0 0 0.2 0 0 0</pose>
    <collision name="collision_2">
      <geometry>
        <box>
          <size>2 1.0 0.2</size>
        </box>
      </geometry>
    </collision>
    <visual name="visual_2">
      <geometry>
        <box>
          <size>2 1.0 0.2</size>
        </box>
      </geometry>
    </visual>
  </link>
  <link name="step_3">
    <pose>0 0 0.4 0 0 0</pose>
    <collision name="collision_3">
      <geometry>
        <box>
          <size>2 1.0 0.2</size>
        </box>
      </geometry>
    </collision>
    <visual name="visual_3">
      <geometry>
        <box>
          <size>2 1.0 0.2</size>
        </box>
      </geometry>
    </visual>
  </link>
</model>
```

## Creating Custom Models

### Simple Room Model

Create a custom room model by creating a directory structure:

```
~/.gazebo/models/my_room/
├── model.config
└── model.sdf
```

**model.config**:
```xml
<?xml version="1.0"?>
<model>
  <name>my_room</name>
  <version>1.0</version>
  <sdf version="1.7">model.sdf</sdf>
  <author>
    <name>Your Name</name>
    <email>your.email@example.com</email>
  </author>
  <description>A simple room for humanoid testing</description>
</model>
```

**model.sdf**:
```xml
<?xml version="1.0" ?>
<sdf version="1.7">
  <model name="my_room">
    <!-- Floor -->
    <link name="floor">
      <pose>0 0 0 0 0 0</pose>
      <collision name="floor_collision">
        <geometry>
          <box>
            <size>10 10 0.1</size>
          </box>
        </geometry>
      </collision>
      <visual name="floor_visual">
        <geometry>
          <box>
            <size>10 10 0.1</size>
          </box>
        </geometry>
        <material>
          <ambient>0.8 0.8 0.8 1</ambient>
          <diffuse>0.8 0.8 0.8 1</diffuse>
        </material>
      </visual>
    </link>

    <!-- Walls -->
    <link name="wall_north">
      <pose>0 5 2.5 0 0 0</pose>
      <collision name="wall_north_collision">
        <geometry>
          <box>
            <size>10 0.2 5</size>
          </box>
        </geometry>
      </collision>
      <visual name="wall_north_visual">
        <geometry>
          <box>
            <size>10 0.2 5</size>
          </box>
        </geometry>
        <material>
          <ambient>0.6 0.6 0.6 1</ambient>
          <diffuse>0.6 0.6 0.6 1</diffuse>
        </material>
      </visual>
    </link>

    <link name="wall_south">
      <pose>0 -5 2.5 0 0 0</pose>
      <collision name="wall_south_collision">
        <geometry>
          <box>
            <size>10 0.2 5</size>
          </box>
        </geometry>
      </collision>
      <visual name="wall_south_visual">
        <geometry>
          <box>
            <size>10 0.2 5</size>
          </box>
        </geometry>
        <material>
          <ambient>0.6 0.6 0.6 1</ambient>
          <diffuse>0.6 0.6 0.6 1</diffuse>
        </material>
      </visual>
    </link>

    <link name="wall_east">
      <pose>5 0 2.5 0 0 0</pose>
      <collision name="wall_east_collision">
        <geometry>
          <box>
            <size>0.2 10 5</size>
          </box>
        </geometry>
      </collision>
      <visual name="wall_east_visual">
        <geometry>
          <box>
            <size>0.2 10 5</size>
          </box>
        </geometry>
        <material>
          <ambient>0.6 0.6 0.6 1</ambient>
          <diffuse>0.6 0.6 0.6 1</diffuse>
        </material>
      </visual>
    </link>

    <link name="wall_west">
      <pose>-5 0 2.5 0 0 0</pose>
      <collision name="wall_west_collision">
        <geometry>
          <box>
            <size>0.2 10 5</size>
          </box>
        </geometry>
      </collision>
      <visual name="wall_west_visual">
        <geometry>
          <box>
            <size>0.2 10 5</size>
          </box>
        </geometry>
        <material>
          <ambient>0.6 0.6 0.6 1</ambient>
          <diffuse>0.6 0.6 0.6 1</diffuse>
        </material>
      </visual>
    </link>

    <!-- Connect walls to floor -->
    <joint name="floor_wall_north" type="fixed">
      <parent>floor</parent>
      <child>wall_north</child>
    </joint>

    <joint name="floor_wall_south" type="fixed">
      <parent>floor</parent>
      <child>wall_south</child>
    </joint>

    <joint name="floor_wall_east" type="fixed">
      <parent>floor</parent>
      <child>wall_east</child>
    </joint>

    <joint name="floor_wall_west" type="fixed">
      <parent>floor</parent>
      <child>wall_west</child>
    </joint>
  </model>
</sdf>
```

## Terrain and Outdoor Environments

### Creating Uneven Terrain

For outdoor humanoid testing, create varied terrain:

```xml
<!-- In your world file -->
<model name="uneven_terrain">
  <pose>10 0 0 0 0 0</pose>
  <!-- Use a heightmap for complex terrain -->
  <link name="terrain_link">
    <collision name="terrain_collision">
      <geometry>
        <heightmap>
          <uri>model://my_terrain/heightmap.png</uri>
          <size>20 20 2</size>  <!-- width, depth, max height -->
          <pos>0 0 0</pos>
        </heightmap>
      </geometry>
    </collision>
    <visual name="terrain_visual">
      <geometry>
        <heightmap>
          <uri>model://my_terrain/heightmap.png</uri>
          <size>20 20 2</size>
        </heightmap>
      </geometry>
    </visual>
  </link>
</model>
```

### Creating a Heightmap

To create a heightmap programmatically:

```python
# create_heightmap.py
import numpy as np
from PIL import Image

def create_terrain_heightmap(width=256, depth=256):
    """Create a heightmap for uneven terrain"""
    # Create base terrain with some variation
    terrain = np.zeros((depth, width), dtype=np.float32)

    # Add some hills and valleys
    for i in range(depth):
        for j in range(width):
            # Create some random but smooth terrain
            x = (j - width/2) / (width/4)
            y = (i - depth/2) / (depth/4)

            # Add multiple noise functions for natural look
            height = (
                0.3 * np.sin(x * 2) * np.cos(y * 2) +
                0.2 * np.sin(x * 4 + y * 3) +
                0.1 * np.random.random() * 0.1
            )

            # Normalize to 0-1 range then scale to max height (2m)
            terrain[i, j] = max(0, min(1, (height + 1) / 2)) * 2.0

    # Convert to 8-bit grayscale image (0-255)
    terrain_normalized = ((terrain / 2.0) * 255).astype(np.uint8)

    # Save as PNG
    img = Image.fromarray(terrain_normalized, mode='L')
    img.save('heightmap.png')

    return terrain

if __name__ == "__main__":
    terrain = create_terrain_heightmap()
    print("Heightmap created: heightmap.png")
```

## Dynamic and Interactive Environments

### Moving Obstacles

Create moving obstacles to test humanoid navigation:

```xml
<model name="moving_obstacle">
  <pose>5 0 0.5 0 0 0</pose>
  <link name="obstacle_link">
    <inertial>
      <mass>1.0</mass>
      <inertia>
        <ixx>0.1</ixx>
        <ixy>0</ixy>
        <ixz>0</ixz>
        <iyy>0.1</iyy>
        <iyz>0</iyz>
        <izz>0.1</izz>
      </inertia>
    </inertial>
    <collision name="collision">
      <geometry>
        <box>
          <size>0.5 0.5 1.0</size>
        </box>
      </geometry>
    </collision>
    <visual name="visual">
      <geometry>
        <box>
          <size>0.5 0.5 1.0</size>
        </box>
      </geometry>
      <material>
        <ambient>1 0 0 1</ambient>
        <diffuse>1 0 0 1</diffuse>
      </material>
    </visual>
  </link>

  <!-- Model plugin for movement -->
  <plugin name="obstacle_mover" filename="libgazebo_ros_p3d.so">
    <always_on>true</always_on>
    <update_rate>100</update_rate>
    <body_name>obstacle_link</body_name>
    <topic_name>moving_obstacle/pose</topic_name>
    <gaussian_noise>0.0</gaussian_noise>
    <frame_name>world</frame_name>
  </plugin>
</model>
```

### Interactive Elements

Add elements that respond to humanoid interaction:

```xml
<!-- Door that can be opened -->
<model name="interactive_door">
  <pose>0 3 1 0 0 0</pose>
  <link name="door_frame">
    <collision name="frame_collision">
      <geometry>
        <box>
          <size>0.1 2.0 2.2</size>
        </box>
      </geometry>
    </collision>
    <visual name="frame_visual">
      <geometry>
        <box>
          <size>0.1 2.0 2.2</size>
        </box>
      </geometry>
      <material>
        <ambient>0.5 0.3 0.1 1</ambient>
        <diffuse>0.5 0.3 0.1 1</diffuse>
      </material>
    </visual>
  </link>

  <link name="door_panel">
    <inertial>
      <mass>10.0</mass>
      <inertia>
        <ixx>5.0</ixx>
        <ixy>0</ixy>
        <ixz>0</ixz>
        <iyy>1.0</iyy>
        <iyz>0</iyz>
        <izz>5.0</izz>
      </inertia>
    </inertial>
    <collision name="panel_collision">
      <geometry>
        <box>
          <size>2.0 0.1 2.2</size>
        </box>
      </geometry>
    </collision>
    <visual name="panel_visual">
      <geometry>
        <box>
          <size>2.0 0.1 2.2</size>
        </box>
      </geometry>
      <material>
        <ambient>0.6 0.6 0.6 1</ambient>
        <diffuse>0.6 0.6 0.6 1</diffuse>
      </material>
    </visual>
  </link>

  <!-- Hinge joint to allow door to open -->
  <joint name="door_hinge" type="revolute">
    <parent>door_frame</parent>
    <child>door_panel</child>
    <axis>
      <xyz>0 1 0</xyz>
      <limit>
        <lower>-1.57</lower>  <!-- -90 degrees -->
        <upper>0.2</upper>    <!-- ~11 degrees (slightly open) -->
      </limit>
      <dynamics>
        <damping>10.0</damping>
        <friction>5.0</friction>
      </dynamics>
    </axis>
    <pose>0.05 0 0 0 0 0</pose>
  </joint>
</model>
```

## Environment Scenarios for Testing

### Balance Testing Scenario

Create an environment to test humanoid balance:

```xml
<!-- Balance beam environment -->
<model name="balance_beam">
  <pose>15 0 0.1 0 0 0</pose>
  <link name="beam_link">
    <collision name="collision">
      <geometry>
        <box>
          <size>4 0.1 0.1</size>  <!-- 4m long, 10cm wide, 10cm high beam -->
        </box>
      </geometry>
    </collision>
    <visual name="visual">
      <geometry>
        <box>
          <size>4 0.1 0.1</size>
        </box>
      </geometry>
      <material>
        <ambient>1 1 0 1</ambient>
        <diffuse>1 1 0 1</diffuse>
      </material>
    </visual>
  </link>
</model>

<!-- Wobble board for advanced balance testing -->
<model name="wobble_board">
  <pose>20 0 0.2 0 0 0</pose>
  <link name="board_link">
    <inertial>
      <mass>5.0</mass>
      <inertia>
        <ixx>1.0</ixx>
        <ixy>0</ixy>
        <ixz>0</ixz>
        <iyy>1.0</iyy>
        <iyz>0</iyz>
        <izz>2.0</izz>
      </inertia>
    </inertial>
    <collision name="collision">
      <geometry>
        <cylinder>
          <radius>0.8</radius>
          <length>0.05</length>
        </cylinder>
      </geometry>
    </collision>
    <visual name="visual">
      <geometry>
        <cylinder>
          <radius>0.8</radius>
          <length>0.05</length>
        </cylinder>
      </geometry>
      <material>
        <ambient>0 1 0 1</ambient>
        <diffuse>0 1 0 1</diffuse>
      </material>
    </visual>
  </link>

  <!-- Support sphere to create wobbling effect -->
  <link name="support_link">
    <collision name="support_collision">
      <geometry>
        <sphere>
          <radius>0.1</radius>
        </sphere>
      </geometry>
    </collision>
    <visual name="support_visual">
      <geometry>
        <sphere>
          <radius>0.1</radius>
        </sphere>
      </geometry>
    </visual>
  </link>

  <!-- Ball joint to allow wobbling -->
  <joint name="wobble_joint" type="ball">
    <parent>support_link</parent>
    <child>board_link</child>
    <pose>0 0 0.1 0 0 0</pose>
  </joint>
</model>
```

## Performance Optimization for Complex Environments

### Level of Detail (LOD)

For complex environments, implement LOD:

```xml
<!-- Use simpler collision geometry than visual geometry -->
<link name="complex_object">
  <!-- Detailed visual for rendering -->
  <visual name="detailed_visual">
    <geometry>
      <mesh>
        <uri>model://complex_object/meshes/detailed.dae</uri>
      </mesh>
    </geometry>
  </visual>

  <!-- Simplified collision geometry -->
  <collision name="simple_collision">
    <geometry>
      <box>
        <size>1.0 0.5 0.8</size>  <!-- Bounding box approximation -->
      </box>
    </geometry>
  </collision>
</link>
```

### Occlusion and Visibility

Control what's rendered based on distance:

```xml
<!-- Use model plugins to control visibility at distance -->
<model name="distant_building">
  <link name="building_link">
    <visual name="building_visual">
      <geometry>
        <box>
          <size>20 20 10</size>
        </box>
      </geometry>
      <transparency>0.5</transparency>  <!-- Partially transparent at distance -->
    </visual>
  </link>
</model>
```

## Testing Environments

### Navigation Test Course

Create a standardized course for humanoid navigation testing:

```xml
<!-- In your world file -->
<model name="navigation_course">
  <!-- Start area -->
  <include>
    <uri>model://cylinder</uri>
    <pose>-5 0 0 0 0 0</pose>
    <box>
      <size>1 1 0.1</size>
    </box>
  </include>

  <!-- Gate 1 -->
  <model name="gate_1">
    <pose>0 0 1 0 0 0</pose>
    <link name="left_pole">
      <collision><geometry><box><size>0.1 0.1 2</size></box></geometry></collision>
      <visual><geometry><box><size>0.1 0.1 2</size></box></geometry></visual>
    </link>
    <link name="right_pole">
      <pose>2 0 0 0 0 0</pose>
      <collision><geometry><box><size>0.1 0.1 2</size></box></geometry></collision>
      <visual><geometry><box><size>0.1 0.1 2</size></box></geometry></visual>
    </link>
  </model>

  <!-- Gate 2 (offset) -->
  <model name="gate_2">
    <pose>3 1 1 0 0 0</pose>
    <link name="left_pole2">
      <collision><geometry><box><size>0.1 0.1 2</size></box></geometry></collision>
      <visual><geometry><box><size>0.1 0.1 2</size></box></geometry></visual>
    </link>
    <link name="right_pole2">
      <pose>2 0 0 0 0 0</pose>
      <collision><geometry><box><size>0.1 0.1 2</size></box></geometry></collision>
      <visual><geometry><box><size>0.1 0.1 2</size></box></geometry></visual>
    </link>
  </model>

  <!-- Finish area -->
  <include>
    <uri>model://cylinder</uri>
    <pose>8 0 0 0 0 0</pose>
    <box>
      <size>1 1 0.1</size>
    </box>
  </include>
</model>
```

## Best Practices for Environment Design

### 1. Realism vs Performance
- Balance visual fidelity with simulation performance
- Use simplified physics models where possible
- Implement appropriate level-of-detail systems

### 2. Safety in Simulation
- Include fail-safes to prevent simulation instability
- Add safety boundaries to prevent robots from leaving the environment
- Implement reasonable physical limits

### 3. Reproducibility
- Document environment parameters
- Use version control for environment files
- Create standardized test scenarios

## Navigation

- **Previous**: [ROS-Gazebo Integration](./ros-gazebo)
- [Module 3: The AI-Robot Brain](../../module-3-ai-brain/overview)
- [Introduction](/)