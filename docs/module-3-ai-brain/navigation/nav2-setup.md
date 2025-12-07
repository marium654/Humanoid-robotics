---
sidebar_position: 1
---

# Nav2 Setup for Humanoid Robots

## Overview

Navigation 2 (Nav2) is the navigation stack for ROS 2 that enables autonomous navigation for robots [21]. For humanoid robots, Nav2 provides path planning, obstacle avoidance, and localization capabilities essential for autonomous movement in complex environments [18].

## Nav2 Architecture for Humanoid Robots

### Core Components

The Nav2 stack consists of several key components [21]:

1. **Navigation Server**: Main orchestrator that coordinates navigation tasks [21]
2. **Local Planner**: Controls robot motion in real-time based on global plan [21]
3. **Global Planner**: Computes optimal path from start to goal [21]
4. **Controller Server**: Executes trajectory following [21]
5. **Recovery Server**: Handles navigation failures with recovery behaviors [21]
6. **Lifecycle Manager**: Manages component lifecycle states [21]

### Humanoid-Specific Considerations

Humanoid robots have unique navigation requirements [18, 51]:
- Bipedal locomotion patterns [18, 51]
- Balance and stability constraints [18, 51]
- Complex kinematic chains [18, 51]
- Multi-modal locomotion (walking, stepping, climbing)

## Installation and Dependencies

### Prerequisites

Before installing Nav2 for humanoid robots:

```bash
# Install ROS 2 Humble dependencies
sudo apt update
sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup
sudo apt install ros-humble-nav2-controller ros-humble-nav2-planners
sudo apt install ros-humble-nav2-behaviors ros-humble-nav2-common
sudo apt install ros-humble-nav2-costmap-2d ros-humble-nav2-world-model
sudo apt install ros-humble-nav2-lifecycle-manager
```

### Humanoid-Specific Packages

For humanoid robots, additional packages may be needed:

```bash
# Install humanoid navigation packages
sudo apt install ros-humble-moveit ros-humble-moveit-ros-planning-interface
sudo apt install ros-humble-ros2-control ros-humble-ros2-controllers
sudo apt install ros-humble-joint-state-broadcaster
```

## Configuration Files

### Main Navigation Parameters

Create the main navigation configuration file:

```yaml
# config/nav2_params.yaml
amcl:
  ros__parameters:
    use_sim_time: True
    alpha1: 0.2
    alpha2: 0.2
    alpha3: 0.2
    alpha4: 0.2
    alpha5: 0.2
    base_frame_id: "base_footprint"
    beam_skip_distance: 0.5
    beam_skip_error_threshold: 0.9
    beam_skip_threshold: 0.3
    do_beamskip: false
    global_frame_id: "map"
    lambda_short: 0.1
    laser_likelihood_max_dist: 2.0
    laser_max_range: 100.0
    laser_min_range: -1.0
    laser_model_type: "likelihood_field"
    max_beams: 60
    max_particles: 2000
    min_particles: 500
    odom_frame_id: "odom"
    pf_err: 0.05
    pf_z: 0.99
    recovery_alpha_fast: 0.0
    recovery_alpha_slow: 0.0
    resample_interval: 1
    robot_model_type: "nav2_amcl::DifferentialMotionModel"
    save_pose_rate: 0.5
    sigma_hit: 0.2
    tf_broadcast: true
    transform_tolerance: 1.0
    update_min_a: 0.2
    update_min_d: 0.25
    z_hit: 0.5
    z_max: 0.05
    z_rand: 0.5
    z_short: 0.05

amcl_map_client:
  ros__parameters:
    use_sim_time: True

amcl_odom_client:
  ros__parameters:
    use_sim_time: True

bt_navigator:
  ros__parameters:
    use_sim_time: True
    global_frame: map
    robot_frame: base_link
    odom_topic: /odom
    bt_loop_duration: 10
    default_server_timeout: 20
    enable_groot_monitoring: True
    groot_zmq_publisher_port: 1666
    groot_zmq_server_port: 1667
    # Specify the path where the BT XML files are located
    plugin_lib_names:
    - nav2_compute_path_to_pose_action_bt_node
    - nav2_follow_path_action_bt_node
    - nav2_back_up_action_bt_node
    - nav2_spin_action_bt_node
    - nav2_wait_action_bt_node
    - nav2_clear_costmap_service_bt_node
    - nav2_is_stuck_condition_bt_node
    - nav2_goal_reached_condition_bt_node
    - nav2_goal_updated_condition_bt_node
    - nav2_initial_pose_received_condition_bt_node
    - nav2_reinitialize_global_localization_service_bt_node
    - nav2_rate_controller_bt_node
    - nav2_distance_controller_bt_node
    - nav2_speed_controller_bt_node
    - nav2_truncate_path_action_bt_node
    - nav2_goal_updater_node_bt_node
    - nav2_recovery_node_bt_node
    - nav2_pipeline_sequence_bt_node
    - nav2_round_robin_node_bt_node
    - nav2_transform_available_condition_bt_node
    - nav2_time_expired_condition_bt_node
    - nav2_path_expiring_timer_condition
    - nav2_distance_traveled_condition_bt_node
    - nav2_single_trigger_bt_node
    - nav2_is_battery_low_condition_bt_node
    - nav2_navigate_through_poses_action_bt_node
    - nav2_navigate_to_pose_action_bt_node
    - nav2_remove_passed_goals_action_bt_node
    - nav2_planner_selector_bt_node
    - nav2_controller_selector_bt_node
    - nav2_goal_checker_selector_bt_node

bt_navigator_navigate_through_poses_rclcpp_node:
  ros__parameters:
    use_sim_time: True

bt_navigator_navigate_to_pose_rclcpp_node:
  ros__parameters:
    use_sim_time: True

controller_server:
  ros__parameters:
    use_sim_time: True
    controller_frequency: 20.0
    min_x_velocity_threshold: 0.001
    min_y_velocity_threshold: 0.5
    min_theta_velocity_threshold: 0.001
    failure_tolerance: 0.3
    progress_checker_plugin: "progress_checker"
    goal_checker_plugin: "goal_checker"
    controller_plugins: ["FollowPath"]

    # Humanoid-specific controller
    FollowPath:
      plugin: "nav2_mppi_controller::MPPIController"
      time_horizon: 1.0
      discretization: 0.3
      frequency: 20.0
      velocity_scaling_factor: 0.05
      model_interface: "RobotDifferentialDrive"
      xy_goal_tolerance: 0.25
      yaw_goal_tolerance: 0.25
      stateful: true
      publish_cost_grid_pc: false
      transform_tolerance: 0.1
      absorbing_boundaries: false
      trap_rotation: true
      k_p: 2.0
      k_d: 0.0
      k_i: 0.0
      scale_velocities: true
      no_overshoot: true
      aux_costmap_node: "local_costmap"
      aux_costmap_node_frequency: 1.0
      aux_costmap_node_reset_distance: 1.0
      collision_cost: 1.0e3
      cost_insensitive: 0.5
      large_data: 1.0e3
      low_data: 1.0e-3
      reference_cost: 0.0
      rotation_cost: 0.0
      target_cost: 0.0
      alpha: 0.0
      beta: 0.0
      gamma: 0.0
      vx_std: 0.2
      vy_std: 0.2
      wxy_std: 0.3
      vx_max: 0.5
      vx_min: -0.2
      vy_max: 0.3
      vy_min: -0.3
      wz_max: 0.6
      wz_min: -0.6
      vx_samples: 15
      vy_samples: 5
      wz_samples: 15

local_costmap:
  local_costmap:
    ros__parameters:
      update_frequency: 5.0
      publish_frequency: 2.0
      global_frame: odom
      robot_base_frame: base_link
      use_sim_time: True
      rolling_window: true
      width: 6
      height: 6
      resolution: 0.05
      robot_radius: 0.3
      plugins: ["voxel_layer", "inflation_layer"]
      inflation_layer:
        plugin: "nav2_costmap_2d::InflationLayer"
        cost_scaling_factor: 3.0
        inflation_radius: 0.55
      voxel_layer:
        plugin: "nav2_costmap_2d::VoxelLayer"
        enabled: True
        publish_voxel_map: True
        origin_z: 0.0
        z_resolution: 0.2
        z_voxels: 8
        max_obstacle_height: 2.0
        mark_threshold: 0
        observation_sources: scan
        scan:
          topic: /scan
          max_obstacle_height: 2.0
          clearing: True
          marking: True
          data_type: "LaserScan"
          raytrace_max_range: 3.0
          raytrace_min_range: 0.0
          obstacle_max_range: 2.5
          obstacle_min_range: 0.0
      always_send_full_costmap: True
  local_costmap_client:
    ros__parameters:
      use_sim_time: True
  local_costmap_rclcpp_node:
    ros__parameters:
      use_sim_time: True

global_costmap:
  global_costmap:
    ros__parameters:
      update_frequency: 1.0
      publish_frequency: 1.0
      global_frame: map
      robot_base_frame: base_link
      use_sim_time: True
      robot_radius: 0.3
      resolution: 0.05
      track_unknown_space: true
      plugins: ["static_layer", "obstacle_layer", "inflation_layer"]
      obstacle_layer:
        plugin: "nav2_costmap_2d::ObstacleLayer"
        enabled: True
        observation_sources: scan
        scan:
          topic: /scan
          max_obstacle_height: 2.0
          clearing: True
          marking: True
          data_type: "LaserScan"
          raytrace_max_range: 3.0
          raytrace_min_range: 0.0
          obstacle_max_range: 2.5
          obstacle_min_range: 0.0
      static_layer:
        plugin: "nav2_costmap_2d::StaticLayer"
        map_subscribe_transient_local: True
      inflation_layer:
        plugin: "nav2_costmap_2d::InflationLayer"
        cost_scaling_factor: 3.0
        inflation_radius: 0.55
      always_send_full_costmap: True
  global_costmap_client:
    ros__parameters:
      use_sim_time: True
  global_costmap_rclcpp_node:
    ros__parameters:
      use_sim_time: True

map_server:
  ros__parameters:
    use_sim_time: True
    yaml_filename: "turtlebot3_world.yaml"

map_saver:
  ros__parameters:
    use_sim_time: True
    save_map_timeout: 5.0
    free_thresh_default: 0.25
    occupied_thresh_default: 0.65

planner_server:
  ros__parameters:
    expected_planner_frequency: 20.0
    use_sim_time: True
    planner_plugins: ["GridBased"]
    GridBased:
      plugin: "nav2_navfn_planner::NavfnPlanner"
      tolerance: 0.5
      use_astar: false
      allow_unknown: true

smoother_server:
  ros__parameters:
    use_sim_time: True
    smoother_plugins: ["simple_smoother"]
    simple_smoother:
      plugin: "nav2_smoother::SimpleSmoother"
      tolerance: 1.0e-10
      max_its: 1000
      do_refinement: True

behavior_server:
  ros__parameters:
    costmap_topic: local_costmap/costmap_raw
    footprint_topic: local_costmap/published_footprint
    cycle_frequency: 10.0
    behavior_plugins: ["spin", "backup", "wait"]
    spin:
      plugin: "nav2_behaviors::Spin"
      spin_dist: 1.57
    backup:
      plugin: "nav2_behaviors::BackUp"
      backup_dist: 0.15
      backup_speed: 0.025
    wait:
      plugin: "nav2_behaviors::Wait"
      wait_duration: 1.0

velocity_smoother:
  ros__parameters:
    use_sim_time: True
    smoothing_frequency: 20.0
    scale_velocities: False
    velocity_timeout: 1.0
    max_velocity: [1.0, 1.0, 1.0]
    min_velocity: [-1.0, -1.0, -1.0]
    max_accel: [2.5, 2.5, 3.2]
    max_decel: [-2.5, -2.5, -3.2]
    odom_topic: "odom"
    odom_duration: 0.1
    cmd_vel_topic: "cmd_vel_smoothed"
    feedback: "OPEN_LOOP"
    velocity_scaling_enabled: True
    velocity_scaling_factor: 1.0

waypoint_follower:
  ros__parameters:
    use_sim_time: True
    loop_rate: 20
    stop_on_failure: false
    waypoint_task_executor_plugin: "wait_at_waypoint"
    wait_at_waypoint:
      plugin: "nav2_waypoint_follower::WaitAtWaypoint"
      enabled: true
      waypoint_pause_duration: 200
```

## Humanoid-Specific Navigation Parameters

### Bipedal Locomotion Configuration

For humanoid robots with bipedal locomotion, special parameters are needed:

```yaml
# Humanoid-specific controller parameters
controller_server:
  ros__parameters:
    # Humanoid-specific controller
    FollowPath:
      plugin: "nav2_mppi_controller::MPPIController"
      # Bipedal-specific parameters
      step_size: 0.3  # Maximum step size for bipedal locomotion
      step_duration: 0.8  # Time to complete a step
      balance_margin: 0.15  # Safety margin for balance
      max_step_height: 0.1  # Maximum step height over obstacles
      walking_speed: 0.4  # Walking speed in m/s
      turning_speed: 0.3  # Turning speed in rad/s
      stance_time: 0.1  # Time in stance phase
      swing_time: 0.3  # Time in swing phase
```

## Launch Files

### Main Navigation Launch File

Create a launch file to start the navigation stack:

```python
# launch/humanoid_navigation_launch.py
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, RegisterEventHandler
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from nav2_common.launch import RewrittenYaml


def generate_launch_description():
    # Launch arguments
    namespace = LaunchConfiguration('namespace')
    use_sim_time = LaunchConfiguration('use_sim_time')
    autostart = LaunchConfiguration('autostart')
    params_file = LaunchConfiguration('params_file')
    default_bt_xml_filename = LaunchConfiguration('default_bt_xml_filename')
    map_subscribe_transient_local = LaunchConfiguration('map_subscribe_transient_local')

    # Launch configuration variables
    lifecycle_nodes = ['controller_server',
                       'planner_server',
                       'recoveries_server',
                       'bt_navigator',
                       'waypoint_follower']

    # Map server parameters
    map_yaml_file = LaunchConfiguration('map')

    # Declare launch arguments
    declare_namespace_cmd = DeclareLaunchArgument(
        'namespace',
        default_value='',
        description='Top-level namespace')

    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true')

    declare_autostart_cmd = DeclareLaunchArgument(
        'autostart',
        default_value='true',
        description='Automatically startup the nav2 stack')

    declare_params_file_cmd = DeclareLaunchArgument(
        'params_file',
        default_value=PathJoinSubstitution(
            [FindPackageShare('humanoid_navigation'), 'config', 'nav2_params.yaml']),
        description='Full path to the ROS2 parameters file to use for all launched nodes')

    declare_bt_xml_cmd = DeclareLaunchArgument(
        'default_bt_xml_filename',
        default_value=PathJoinSubstitution(
            [FindPackageShare('nav2_bt_navigator'), 'behavior_trees', 'navigate_w_replanning_and_recovery.xml']),
        description='Full path to the behavior tree xml file to use')

    declare_map_subscribe_transient_local_cmd = DeclareLaunchArgument(
        'map_subscribe_transient_local',
        default_value='false',
        description='Whether to set the map subscriber to transient local')

    # Map server node
    map_server_node = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        parameters=[{'yaml_filename': map_yaml_file},
                   {'use_sim_time': use_sim_time}],
        output='screen')

    # Lifecycle manager
    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager',
        namespace=namespace,
        parameters=[{'use_sim_time': use_sim_time},
                   {'autostart': autostart},
                   {'node_names': lifecycle_nodes}],
        output='screen')

    # Return the launch description
    return LaunchDescription([
        declare_namespace_cmd,
        declare_use_sim_time_cmd,
        declare_autostart_cmd,
        declare_params_file_cmd,
        declare_bt_xml_cmd,
        declare_map_subscribe_transient_local_cmd,
        map_server_node,
        lifecycle_manager
    ])
```

## Costmap Configuration for Humanoid Robots

### Local Costmap for Humanoid Navigation

```yaml
# config/local_costmap_params.yaml
local_costmap:
  local_costmap:
    ros__parameters:
      update_frequency: 5.0
      publish_frequency: 2.0
      global_frame: odom
      robot_base_frame: base_link
      use_sim_time: True
      rolling_window: true
      width: 6  # Increased for humanoid safety margin
      height: 6
      resolution: 0.05  # High resolution for precise navigation
      robot_radius: 0.4  # Larger radius for humanoid safety
      plugins: ["voxel_layer", "inflation_layer"]
      inflation_layer:
        plugin: "nav2_costmap_2d::InflationLayer"
        cost_scaling_factor: 3.0
        inflation_radius: 0.6  # Larger inflation for humanoid safety
      voxel_layer:
        plugin: "nav2_costmap_2d::VoxelLayer"
        enabled: True
        publish_voxel_map: True
        origin_z: 0.0
        z_resolution: 0.2
        z_voxels: 16  # Increased for humanoid height
        max_obstacle_height: 2.0
        mark_threshold: 0
        observation_sources: scan
        scan:
          topic: /scan
          max_obstacle_height: 2.0
          clearing: True
          marking: True
          data_type: "LaserScan"
          raytrace_max_range: 5.0  # Extended range for humanoid planning
          raytrace_min_range: 0.0
          obstacle_max_range: 4.0  # Extended range for humanoid planning
          obstacle_min_range: 0.0
      always_send_full_costmap: True
```

## Navigation Testing and Validation

### Basic Navigation Test

Test the navigation setup with a simple goal:

```bash
# Set initial pose
ros2 topic pub /initialpose geometry_msgs/PoseWithCovarianceStamped "header:
  frame_id: 'map'
pose:
  pose:
    position:
      x: 0.0
      y: 0.0
      z: 0.0
    orientation:
      x: 0.0
      y: 0.0
      z: 0.0
      w: 1.0
  covariance: [0.25, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.25, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.06853891945200942]"

# Send navigation goal
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "pose:
  header:
    frame_id: 'map'
  pose:
    position:
      x: 1.0
      y: 1.0
      z: 0.0
    orientation:
      x: 0.0
      y: 0.0
      z: 0.0
      w: 1.0"
```

### Navigation Performance Metrics

Monitor navigation performance with these metrics:

```bash
# Monitor navigation status
ros2 topic echo /navigation/status

# Monitor costmap
ros2 run rviz2 rviz2 -d $(ros2 pkg prefix nav2_bringup)/share/nav2_bringup/rviz/nav2_default_view.rviz

# Monitor trajectory execution
ros2 topic echo /local_plan
ros2 topic echo /global_plan
```

## Integration with Isaac Sim

### Isaac Sim Navigation Bridge

Connect Isaac Sim with Nav2 for simulation:

```python
# Isaac Sim to Nav2 bridge
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry

class IsaacSimNavBridge(Node):
    def __init__(self):
        super().__init__('isaac_sim_nav_bridge')

        # Publisher for robot commands
        self.cmd_vel_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        # Subscriber for laser scan from Isaac Sim
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        # Subscriber for odometry from Isaac Sim
        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        # Publisher for navigation goals
        self.nav_goal_pub = self.create_publisher(
            PoseStamped,
            '/goal_pose',
            10
        )

    def scan_callback(self, msg):
        # Process laser scan data from Isaac Sim
        pass

    def odom_callback(self, msg):
        # Process odometry data from Isaac Sim
        pass
```

## Troubleshooting

### Common Issues

1. **Localization Failure**: Ensure proper sensor configuration and map quality
2. **Path Planning Failure**: Check costmap configuration and obstacle detection
3. **Controller Issues**: Verify robot footprint and kinematic constraints
4. **Performance Issues**: Adjust update frequencies and resolution parameters

### Debugging Commands

```bash
# Check all navigation nodes
ros2 lifecycle list

# Check costmap status
ros2 topic echo /local_costmap/costmap

# Check TF frames
ros2 run tf2_tools view_frames

# Check navigation logs
ros2 launch nav2_bringup rviz_launch.py
```

## Next Steps

After setting up Nav2, proceed to:
- [Implement Reinforcement Learning](./reinforcement-learning.md)
- [Add Nav2 Configuration Examples](../navigation/nav2-config-examples.md)
- [Configure Perception Integration](../perception/pipelines.md)

## Cross-References

- [ROS 2 Navigation Concepts](../../module-1-ros2/concepts/nodes-topics-services.md) - Understanding ROS 2 fundamentals for navigation
- [Digital Twin Navigation](../../module-2-digital-twin/integration/environment-building.md) - Building navigation environments in simulation
- [Perception for Navigation](../perception/pipelines.md) - Integrating perception with navigation systems
- [VLA Navigation](../../module-4-vla/action-planning/llm-planning.md) - Cognitive planning for navigation tasks