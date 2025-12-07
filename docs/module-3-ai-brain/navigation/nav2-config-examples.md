---
sidebar_position: 3
---

# Nav2 Configuration Examples

## Overview

This document provides practical examples of Nav2 configuration files for humanoid robots. These examples demonstrate how to configure various navigation components to work effectively with humanoid robot platforms.

## Basic Configuration Example

### Complete Nav2 Configuration

```yaml
# config/humanoid_nav2_config.yaml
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
      robot_radius: 0.4  # Larger for humanoid safety
      plugins: ["voxel_layer", "inflation_layer"]
      inflation_layer:
        plugin: "nav2_costmap_2d::InflationLayer"
        cost_scaling_factor: 3.0
        inflation_radius: 0.6  # Larger for humanoid safety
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
          raytrace_max_range: 5.0
          raytrace_min_range: 0.0
          obstacle_max_range: 4.0
          obstacle_min_range: 0.0
      always_send_full_costmap: True

global_costmap:
  global_costmap:
    ros__parameters:
      update_frequency: 1.0
      publish_frequency: 1.0
      global_frame: map
      robot_base_frame: base_link
      use_sim_time: True
      robot_radius: 0.4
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
        inflation_radius: 0.6
      always_send_full_costmap: True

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

## Costmap Configuration Examples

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
  local_costmap_client:
    ros__parameters:
      use_sim_time: True
  local_costmap_rclcpp_node:
    ros__parameters:
      use_sim_time: True
```

### Global Costmap for Humanoid Navigation

```yaml
# config/global_costmap_params.yaml
global_costmap:
  global_costmap:
    ros__parameters:
      update_frequency: 1.0
      publish_frequency: 1.0
      global_frame: map
      robot_base_frame: base_link
      use_sim_time: True
      robot_radius: 0.4  # Humanoid-specific radius
      resolution: 0.05  # Higher resolution for precision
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
        inflation_radius: 0.6  # Larger for humanoid safety
      always_send_full_costmap: True
  global_costmap_client:
    ros__parameters:
      use_sim_time: True
  global_costmap_rclcpp_node:
    ros__parameters:
      use_sim_time: True
```

## Controller Configuration Examples

### Humanoid-Specific Controller

```yaml
# config/humanoid_controller.yaml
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
      # Bipedal-specific parameters
      step_size: 0.3  # Maximum step size for bipedal locomotion
      step_duration: 0.8  # Time to complete a step
      balance_margin: 0.15  # Safety margin for balance
      max_step_height: 0.1  # Maximum step height over obstacles
      walking_speed: 0.4  # Walking speed in m/s
      turning_speed: 0.3  # Turning speed in rad/s
      stance_time: 0.1  # Time in stance phase
      swing_time: 0.3  # Time in swing phase
      # Standard MPPI parameters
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
```

## Behavior Tree Configuration

### Custom Behavior Tree for Humanoid Navigation

```yaml
# config/humanoid_bt_navigator.yaml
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
    plugin_lib_names:
    # Standard navigation nodes
    - nav2_compute_path_to_pose_action_bt_node
    - nav2_follow_path_action_bt_node
    - nav2_back_up_action_bt_node
    - nav2_spin_action_bt_node
    - nav2_wait_action_bt_node
    - nav2_clear_costmap_service_bt_node
    # Humanoid-specific behavior nodes
    - nav2_adjust_balance_action_bt_node
    - nav2_climb_stairs_action_bt_node
    - nav2_step_over_obstacle_action_bt_node
    # Recovery behaviors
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
```

## Recovery Configuration

### Humanoid-Specific Recovery Behaviors

```yaml
# config/humanoid_recovery.yaml
behavior_server:
  ros__parameters:
    costmap_topic: local_costmap/costmap_raw
    footprint_topic: local_costmap/published_footprint
    cycle_frequency: 10.0
    behavior_plugins: ["spin", "backup", "wait", "balance_recovery", "step_over"]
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
    balance_recovery:
      plugin: "nav2_humanoid_behaviors::BalanceRecovery"
      max_recovery_attempts: 3
      recovery_timeout: 5.0
    step_over:
      plugin: "nav2_humanoid_behaviors::StepOver"
      max_step_height: 0.1
      step_over_timeout: 10.0
```

## Launch File Configuration

### Complete Launch File with Parameters

```xml
<!-- launch/humanoid_nav2.launch.py -->
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node, LifecycleNode
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # Launch arguments
    namespace = LaunchConfiguration('namespace')
    use_sim_time = LaunchConfiguration('use_sim_time')
    autostart = LaunchConfiguration('autostart')
    params_file = LaunchConfiguration('params_file')
    default_bt_xml_filename = LaunchConfiguration('default_bt_xml_filename')
    map_subscribe_transient_local = LaunchConfiguration('map_subscribe_transient_local')

    # Package locations
    pkg_nav2_bringup = FindPackageShare('nav2_bringup')
    pkg_humanoid_nav2 = FindPackageShare('humanoid_nav2')

    # Map server
    map_server_cmd = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        parameters=[{
            'yaml_filename': LaunchConfiguration('map'),
            'use_sim_time': use_sim_time
        }],
        output='screen'
    )

    # Lifecycle manager
    lifecycle_manager_cmd = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager',
        namespace=namespace,
        parameters=[{
            'use_sim_time': use_sim_time,
            'autostart': autostart,
            'node_names': [
                'map_server',
                'planner_server',
                'controller_server',
                'recoveries_server',
                'bt_navigator',
                'waypoint_follower'
            ]
        }],
        output='screen'
    )

    # Static transform publisher for humanoid base
    static_transform_publisher_cmd = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_footprint_publisher',
        arguments=['0', '0', '0', '0', '0', '0', 'base_link', 'base_footprint']
    )

    # Return the launch description
    return LaunchDescription([
        # Launch arguments
        DeclareLaunchArgument(
            'namespace', default_value='',
            description='Top-level namespace'),
        DeclareLaunchArgument(
            'use_sim_time', default_value='false',
            description='Use simulation (Gazebo) clock if true'),
        DeclareLaunchArgument(
            'autostart', default_value='true',
            description='Automatically startup the nav2 stack'),
        DeclareLaunchArgument(
            'params_file',
            default_value=PathJoinSubstitution([
                FindPackageShare('humanoid_nav2'), 'config', 'humanoid_nav2_config.yaml'
            ]),
            description='Full path to the ROS2 parameters file to use for all launched nodes'),
        DeclareLaunchArgument(
            'default_bt_xml_filename',
            default_value=PathJoinSubstitution([
                FindPackageShare('nav2_bt_navigator'), 'behavior_trees', 'navigate_w_replanning_and_recovery.xml'
            ]),
            description='Full path to the behavior tree xml file to use'),
        DeclareLaunchArgument(
            'map_subscribe_transient_local', default_value='false',
            description='Whether to set the map subscriber to transient local'),

        # Nodes
        map_server_cmd,
        lifecycle_manager_cmd,
        static_transform_publisher_cmd,
    ])
```

## Parameter Tuning Guidelines

### Performance Optimization

```yaml
# Performance tuning parameters
performance_tuning:
  ros__parameters:
    # Costmap update frequencies
    local_costmap:
      update_frequency: 10.0  # Higher for more responsive obstacle avoidance
      publish_frequency: 5.0  # Balance between responsiveness and CPU usage

    # Controller parameters for humanoid stability
    controller_server:
      controller_frequency: 30.0  # Higher for better humanoid control
      min_x_velocity_threshold: 0.001  # Very low for precise control
      min_y_velocity_threshold: 0.01  # Low for humanoid lateral movement
      min_theta_velocity_threshold: 0.005  # Low for precise turning

    # Planner parameters for humanoid path planning
    planner_server:
      expected_planner_frequency: 10.0  # Balance between planning and execution
```

## Troubleshooting Configuration

### Common Issues and Solutions

```yaml
# Troubleshooting configuration
troubleshooting:
  ros__parameters:
    # For localization issues
    amcl:
      max_particles: 3000  # Increase if localization is unstable
      min_particles: 500   # Minimum particles for good estimation
      alpha_fast: 0.2      # Rate of learning new features
      alpha_slow: 0.01     # Rate of forgetting old features

    # For navigation issues
    controller_server:
      xy_goal_tolerance: 0.5  # Increase if robot struggles to reach goals
      yaw_goal_tolerance: 0.5 # Increase for larger orientation tolerance

    # For obstacle avoidance
    local_costmap:
      inflation_radius: 1.0   # Increase for safer navigation
      robot_radius: 0.5       # Increase for larger safety margin
```

These configuration examples provide a solid foundation for setting up Nav2 with humanoid robots. Each configuration file addresses specific aspects of navigation while considering the unique requirements of bipedal locomotion and humanoid kinematics.