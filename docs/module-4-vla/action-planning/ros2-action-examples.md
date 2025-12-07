---
sidebar_position: 4
---

# ROS 2 Action Server/Client Examples

## Overview

This document provides practical examples of ROS 2 action servers and clients specifically designed for Vision-Language-Action (VLA) systems in humanoid robotics. Actions are ideal for long-running tasks that require feedback and the ability to be canceled, making them perfect for complex VLA operations.

## Basic Action Server Example

### Custom Action Definition

First, let's define a custom action for humanoid manipulation tasks:

```python
# action/HumanoidManipulation.action
# Goal definition
string object_name
string action_type  # "grasp", "place", "transport", "inspect"
string target_location
---
# Result definition
bool success
string message
float64 execution_time
---
# Feedback definition
string current_state
float64 progress_percentage
string status_message
```

### Action Server Implementation

```python
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.node import Node
from vla_msgs.action import HumanoidManipulation
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup
import time
import threading
from enum import Enum

class ExecutionState(Enum):
    IDLE = "idle"
    NAVIGATING = "navigating"
    APPROACHING_OBJECT = "approaching_object"
    GRASPING = "grasping"
    TRANSPORTING = "transporting"
    PLACING = "placing"
    COMPLETING = "completing"
    ERROR = "error"


class RobotInterface:
    """Simplified robot interface for humanoid manipulation."""

    def __init__(self):
        pass  # Robot interface initialized

    def navigate_to_object(self, object_name):
        """Navigate to the specified object."""
        # In real implementation, this would connect to navigation system
        return True

    def locate_object(self, object_name):
        """Locate the specified object in the environment."""
        # In real implementation, this would use perception system
        return {"x": 0.0, "y": 0.0, "z": 0.0}

    def grasp_object(self, object_pose):
        """Grasp an object at the specified pose."""
        # In real implementation, this would control robot arms
        return True

    def place_object(self, target_location):
        """Place object at the target location."""
        # In real implementation, this would control robot arms
        return True

    def get_logger(self):
        """Get logger for this interface."""
        import rclpy
        return rclpy.logging.get_logger('robot_interface')

class HumanoidManipulationActionServer(Node):
    def __init__(self):
        super().__init__('humanoid_manipulation_action_server')

        # Initialize action server with a reentrant callback group
        # to allow concurrent execution of callbacks
        callback_group = ReentrantCallbackGroup()

        self._action_server = ActionServer(
            self,
            HumanoidManipulation,
            'humanoid_manipulation',
            execute_callback=self.execute_callback,
            callback_group=callback_group,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )

        # Robot interface (in real implementation, this would connect to actual hardware)
        self.robot_interface = RobotInterface()

        # Action state tracking
        self.current_execution_state = ExecutionState.IDLE
        self._goal_handle = None
        self._cancel_requested = False

        self.get_logger().info('Humanoid Manipulation Action Server initialized')

    def goal_callback(self, goal_request):
        """Accept or reject a goal request."""
        self.get_logger().info(f'Received goal request to {goal_request.action_type} {goal_request.object_name}')

        # Validate the goal
        if not self.validate_goal(goal_request):
            self.get_logger().info('Rejecting goal request due to invalid parameters')
            return GoalResponse.REJECT

        self.get_logger().info('Accepting goal request')
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        """Accept or reject a cancel request."""
        self.get_logger().info('Received cancel request')
        self._cancel_requested = True
        return CancelResponse.ACCEPT

    def validate_goal(self, goal_request):
        """Validate the incoming goal request."""
        # Check if object name is provided
        if not goal_request.object_name:
            self.get_logger().error('Object name not provided')
            return False

        # Check if action type is valid
        valid_actions = ['grasp', 'place', 'transport', 'inspect']
        if goal_request.action_type not in valid_actions:
            self.get_logger().error(f'Invalid action type: {goal_request.action_type}')
            return False

        # Check if target location is needed and provided for relevant actions
        if goal_request.action_type in ['place', 'transport'] and not goal_request.target_location:
            self.get_logger().error('Target location required for place/transport actions')
            return False

        return True

    def execute_callback(self, goal_handle):
        """Execute the goal."""
        self.get_logger().info('Executing goal...')

        # Store goal handle for potential cancellation
        self._goal_handle = goal_handle
        self._cancel_requested = False

        # Initialize result
        result = HumanoidManipulation.Result()
        result.success = False
        result.message = "Action failed"
        result.execution_time = 0.0

        # Get start time
        start_time = time.time()

        try:
            # Update execution state
            self.current_execution_state = ExecutionState.NAVIGATING
            goal_handle.publish_feedback(self.create_feedback("Navigating to object", 10.0))

            # Step 1: Navigate to object
            if self._cancel_requested:
                result.message = "Action canceled during navigation"
                goal_handle.canceled()
                return result

            if not self.navigate_to_object(goal_handle, goal_request.object_name):
                result.message = "Failed to navigate to object"
                goal_handle.abort()
                return result

            # Step 2: Approach object
            self.current_execution_state = ExecutionState.APPROACHING_OBJECT
            goal_handle.publish_feedback(self.create_feedback("Approaching object", 30.0))

            if self._cancel_requested:
                result.message = "Action canceled during approach"
                goal_handle.canceled()
                return result

            if not self.approach_object(goal_handle, goal_request.object_name):
                result.message = "Failed to approach object"
                goal_handle.abort()
                return result

            # Step 3: Execute requested action
            if goal_request.action_type == 'grasp':
                self.current_execution_state = ExecutionState.GRASPING
                goal_handle.publish_feedback(self.create_feedback("Grasping object", 60.0))

                if self._cancel_requested:
                    result.message = "Action canceled during grasping"
                    goal_handle.canceled()
                    return result

                success = self.grasp_object(goal_handle, goal_request.object_name)

            elif goal_request.action_type == 'place':
                self.current_execution_state = ExecutionState.PLACING
                goal_handle.publish_feedback(self.create_feedback("Placing object", 60.0))

                if self._cancel_requested:
                    result.message = "Action canceled during placement"
                    goal_handle.canceled()
                    return result

                success = self.place_object(goal_handle, goal_request.target_location)

            elif goal_request.action_type == 'transport':
                self.current_execution_state = ExecutionState.TRANSPORTING
                goal_handle.publish_feedback(self.create_feedback("Transporting object", 60.0))

                if self._cancel_requested:
                    result.message = "Action canceled during transport"
                    goal_handle.canceled()
                    return result

                # First grasp, then navigate to target, then place
                if not self.grasp_object(goal_handle, goal_request.object_name):
                    result.message = "Failed to grasp object for transport"
                    goal_handle.abort()
                    return result

                # Navigate to target location
                if not self.navigate_to_location(goal_handle, goal_request.target_location):
                    result.message = "Failed to navigate to target location"
                    goal_handle.abort()
                    return result

                success = self.place_object(goal_handle, goal_request.target_location)

            elif goal_request.action_type == 'inspect':
                self.current_execution_state = ExecutionState.COMPLETING
                goal_handle.publish_feedback(self.create_feedback("Inspecting object", 80.0))

                if self._cancel_requested:
                    result.message = "Action canceled during inspection"
                    goal_handle.canceled()
                    return result

                success = self.inspect_object(goal_handle, goal_request.object_name)

            else:
                result.message = f"Unknown action type: {goal_request.action_type}"
                goal_handle.abort()
                return result

            # Check if action was successful
            if success:
                result.success = True
                result.message = f"Successfully completed {goal_request.action_type} action"
                result.execution_time = time.time() - start_time
                goal_handle.succeed()
            else:
                result.message = f"Failed to complete {goal_request.action_type} action"
                goal_handle.abort()

        except Exception as e:
            self.get_logger().error(f'Exception during action execution: {str(e)}')
            result.message = f"Exception during execution: {str(e)}"
            goal_handle.abort()

        finally:
            # Reset execution state
            self.current_execution_state = ExecutionState.IDLE
            self._goal_handle = None

        return result

    def create_feedback(self, status_message, progress):
        """Create feedback message."""
        feedback_msg = HumanoidManipulation.Feedback()
        feedback_msg.current_state = self.current_execution_state.value
        feedback_msg.progress_percentage = progress
        feedback_msg.status_message = status_message
        return feedback_msg

    def navigate_to_object(self, goal_handle, object_name):
        """Navigate to the specified object."""
        # In real implementation, this would use navigation stack
        self.get_logger().info(f'Navigating to {object_name}')

        # Simulate navigation (in real implementation, this would be actual navigation)
        for i in range(5):
            if self._cancel_requested:
                return False
            time.sleep(0.5)  # Simulate navigation time
            goal_handle.publish_feedback(self.create_feedback(f"Navigating to {object_name}", 10.0 + i*4.0))

        return True

    def navigate_to_location(self, goal_handle, location):
        """Navigate to the specified location."""
        self.get_logger().info(f'Navigating to {location}')

        # Simulate navigation
        for i in range(5):
            if self._cancel_requested:
                return False
            time.sleep(0.5)
            goal_handle.publish_feedback(self.create_feedback(f"Navigating to {location}", 10.0 + i*4.0))

        return True

    def approach_object(self, goal_handle, object_name):
        """Approach the specified object."""
        self.get_logger().info(f'Approaching {object_name}')

        # Simulate approach
        for i in range(3):
            if self._cancel_requested:
                return False
            time.sleep(0.3)
            goal_handle.publish_feedback(self.create_feedback(f"Approaching {object_name}", 30.0 + i*10.0))

        return True

    def grasp_object(self, goal_handle, object_name):
        """Grasp the specified object."""
        self.get_logger().info(f'Grasping {object_name}')

        # Simulate grasping
        for i in range(4):
            if self._cancel_requested:
                return False
            time.sleep(0.4)
            goal_handle.publish_feedback(self.create_feedback(f"Grasping {object_name}", 60.0 + i*10.0))

        # Simulate success (in real implementation, check actual grasp success)
        return True

    def place_object(self, goal_handle, location):
        """Place object at the specified location."""
        self.get_logger().info(f'Placing object at {location}')

        # Simulate placement
        for i in range(4):
            if self._cancel_requested:
                return False
            time.sleep(0.4)
            goal_handle.publish_feedback(self.create_feedback(f"Placing object at {location}", 60.0 + i*10.0))

        # Simulate success
        return True

    def inspect_object(self, goal_handle, object_name):
        """Inspect the specified object."""
        self.get_logger().info(f'Inspecting {object_name}')

        # Simulate inspection
        for i in range(3):
            if self._cancel_requested:
                return False
            time.sleep(0.5)
            goal_handle.publish_feedback(self.create_feedback(f"Inspecting {object_name}", 80.0 + i*6.6))

        # Simulate success
        return True

def main(args=None):
    rclpy.init(args=args)

    # Use multi-threaded executor to handle multiple goals
    executor = MultiThreadedExecutor(num_threads=4)

    action_server = HumanoidManipulationActionServer()
    executor.add_node(action_server)

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        action_server.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Action Client Example

### Basic Action Client

```python
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from vla_msgs.action import HumanoidManipulation
import time

class HumanoidManipulationClient(Node):
    def __init__(self):
        super().__init__('humanoid_manipulation_client')
        self._action_client = ActionClient(
            self,
            HumanoidManipulation,
            'humanoid_manipulation'
        )

    def send_goal(self, object_name, action_type, target_location=""):
        """Send a goal to the action server."""
        # Wait for the action server to be available
        self._action_client.wait_for_server()

        # Create the goal message
        goal_msg = HumanoidManipulation.Goal()
        goal_msg.object_name = object_name
        goal_msg.action_type = action_type
        goal_msg.target_location = target_location

        # Send the goal and get a future
        self.get_logger().info(f'Sending goal: {action_type} {object_name} at {target_location}')
        send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )

        # Add done callback to handle the result
        send_goal_future.add_done_callback(self.goal_response_callback)

        return send_goal_future

    def goal_response_callback(self, future):
        """Handle the goal response."""
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return

        self.get_logger().info('Goal accepted')

        # Get the result
        get_result_future = goal_handle.get_result_async()
        get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        """Handle the result."""
        result = future.result().result
        self.get_logger().info(f'Result: {result.message}, Success: {result.success}, Time: {result.execution_time:.2f}s')

    def feedback_callback(self, feedback_msg):
        """Handle feedback during execution."""
        feedback = feedback_msg.feedback
        self.get_logger().info(
            f'Feedback: {feedback.status_message} '
            f'(State: {feedback.current_state}, Progress: {feedback.progress_percentage:.1f}%)'
        )

def main(args=None):
    rclpy.init(args=args)

    client = HumanoidManipulationClient()

    # Example: Send a grasp goal
    future = client.send_goal("red cup", "grasp", "kitchen counter")

    # Spin until the goal is done
    while rclpy.ok():
        rclpy.spin_once(client)
        if future.done():
            break

    client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Advanced Action Server with Perception Integration

### Perception-Enhanced Action Server

```python
import rclpy
from rclpy.action import ActionServer
from rclpy.node import Node
from vla_msgs.action import HumanoidManipulation
from sensor_msgs.msg import Image, PointCloud2
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
import cv2
from cv_bridge import CvBridge
import numpy as np
from typing import Optional

class PerceptionEnhancedManipulationServer(Node):
    def __init__(self):
        super().__init__('perception_enhanced_manipulation_server')

        # Action server
        self._action_server = ActionServer(
            self,
            HumanoidManipulation,
            'perception_manipulation',
            execute_callback=self.execute_callback
        )

        # Perception subscriptions
        self.image_sub = self.create_subscription(
            Image,
            '/camera/rgb/image_raw',
            self.image_callback,
            10
        )

        self.pose_sub = self.create_subscription(
            PoseStamped,
            '/detected_object_pose',
            self.object_pose_callback,
            10
        )

        # Publishers
        self.bridge = CvBridge()
        self.latest_image = None
        self.object_poses = {}  # Dictionary to store object poses

        self.get_logger().info('Perception Enhanced Manipulation Server initialized')

    def image_callback(self, msg):
        """Handle incoming image data."""
        try:
            # Convert ROS Image to OpenCV format
            self.latest_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        except Exception as e:
            self.get_logger().error(f'Error converting image: {e}')

    def object_pose_callback(self, msg):
        """Handle incoming object pose data."""
        # In real implementation, this would come from perception pipeline
        object_name = msg.header.frame_id  # Simplified - in practice, object name might come from elsewhere
        self.object_poses[object_name] = msg.pose

    def execute_callback(self, goal_handle):
        """Execute the goal with perception enhancement."""
        self.get_logger().info(f'Executing perception-enhanced manipulation: {goal_handle.request.action_type} {goal_handle.request.object_name}')

        result = HumanoidManipulation.Result()
        result.success = False
        result.message = "Action failed"
        result.execution_time = 0.0

        start_time = time.time()

        try:
            # Use perception data to enhance the action
            object_pose = self.get_object_pose(goal_handle.request.object_name)

            if object_pose is None:
                # If we don't have the pose, try to detect it using vision
                object_pose = self.detect_object_vision(goal_handle.request.object_name)

                if object_pose is None:
                    result.message = f"Could not locate {goal_handle.request.object_name}"
                    goal_handle.abort()
                    return result

            # Update goal with precise pose information
            precise_goal = self.refine_goal_with_perception(
                goal_handle.request,
                object_pose
            )

            # Execute the refined action
            success = self.execute_refined_action(goal_handle, precise_goal)

            if success:
                result.success = True
                result.message = f"Successfully completed {goal_handle.request.action_type} action with perception enhancement"
                result.execution_time = time.time() - start_time
                goal_handle.succeed()
            else:
                result.message = f"Failed to complete {goal_handle.request.action_type} action"
                goal_handle.abort()

        except Exception as e:
            self.get_logger().error(f'Exception during perception-enhanced execution: {str(e)}')
            result.message = f"Exception during execution: {str(e)}"
            goal_handle.abort()

        return result

    def get_object_pose(self, object_name):
        """Get the latest pose for the specified object."""
        return self.object_poses.get(object_name)

    def detect_object_vision(self, object_name):
        """Use vision to detect and locate the specified object."""
        if self.latest_image is None:
            self.get_logger().warn('No image data available for object detection')
            return None

        # In real implementation, this would use a computer vision model
        # to detect and locate the object in the image
        self.get_logger().info(f'Detecting {object_name} using vision...')

        # Simulate object detection (in real implementation, this would be actual CV processing)
        # Return a dummy pose for simulation
        from geometry_msgs.msg import Pose
        dummy_pose = Pose()
        dummy_pose.position.x = 1.0
        dummy_pose.position.y = 0.5
        dummy_pose.position.z = 0.0
        dummy_pose.orientation.w = 1.0

        return dummy_pose

    def refine_goal_with_perception(self, original_goal, object_pose):
        """Refine the original goal using perception data."""
        # Create a refined goal with more precise positioning
        refined_goal = {
            'object_name': original_goal.object_name,
            'action_type': original_goal.action_type,
            'target_location': original_goal.target_location,
            'object_pose': object_pose,
            'approach_offset': self.calculate_approach_offset(object_pose, original_goal.action_type)
        }

        return refined_goal

    def calculate_approach_offset(self, object_pose, action_type):
        """Calculate the optimal approach offset based on action type."""
        # Different actions require different approach positions
        if action_type == 'grasp':
            # For grasping, approach from a safe distance in front
            offset = {'x': -0.3, 'y': 0.0, 'z': 0.1}  # 30cm back, slightly higher
        elif action_type == 'inspect':
            # For inspection, approach for optimal viewing angle
            offset = {'x': -0.5, 'y': 0.0, 'z': 0.2}  # 50cm back, higher for better view
        else:
            offset = {'x': 0.0, 'y': 0.0, 'z': 0.0}

        return offset

    def execute_refined_action(self, goal_handle, refined_goal):
        """Execute the refined action."""
        # In real implementation, this would use the refined goal data
        # to execute more precise manipulation

        # Simulate execution
        for i in range(10):
            time.sleep(0.2)
            progress = 10.0 + i * 9.0  # 10% to 100%
            feedback_msg = HumanoidManipulation.Feedback()
            feedback_msg.current_state = "executing"
            feedback_msg.progress_percentage = progress
            feedback_msg.status_message = f"Executing refined action for {refined_goal['object_name']}"
            goal_handle.publish_feedback(feedback_msg)

        # Simulate success
        return True
```

## VLA-Specific Action Examples

### Vision-Language-Action Coordination Server

```python
import rclpy
from rclpy.action import ActionServer
from rclpy.node import Node
from vla_msgs.action import VlaTask
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import Image
from vla_msgs.msg import MultiModalInput, CognitiveOutput

class VlaCoordinationActionServer(Node):
    def __init__(self):
        super().__init__('vla_coordination_action_server')

        # Action server for high-level VLA tasks
        self._action_server = ActionServer(
            self,
            VlaTask,
            'vla_coordination',
            execute_callback=self.execute_callback
        )

        # Subscriptions for multi-modal input
        self.language_sub = self.create_subscription(
            String,
            '/natural_language_command',
            self.language_callback,
            10
        )

        self.image_sub = self.create_subscription(
            Image,
            '/camera/rgb/image_raw',
            self.image_callback,
            10
        )

        # Publishers for cognitive output
        self.cognitive_pub = self.create_publisher(
            CognitiveOutput,
            '/cognitive_output',
            10
        )

        # Internal state
        self.latest_language = None
        self.latest_image = None
        self.vla_engine = VlaEngine()  # This would be your VLA processing engine

    def language_callback(self, msg):
        """Handle incoming language commands."""
        self.latest_language = msg.data

    def image_callback(self, msg):
        """Handle incoming visual input."""
        self.latest_image = msg

    def execute_callback(self, goal_handle):
        """Execute a VLA coordination task."""
        self.get_logger().info(f'Executing VLA task: {goal_handle.request.task_description}')

        result = VlaTask.Result()
        result.success = False
        result.message = "VLA task failed"
        result.execution_time = 0.0

        start_time = time.time()

        try:
            # Process the goal through the VLA pipeline
            multimodal_input = self.prepare_multimodal_input(goal_handle.request)

            if multimodal_input is None:
                result.message = "Could not prepare multi-modal input"
                goal_handle.abort()
                return result

            # Process through VLA engine
            cognitive_result = self.vla_engine.process_request(
                multimodal_input,
                goal_handle.request.task_description
            )

            # Execute the cognitive plan
            execution_success = self.execute_cognitive_plan(
                goal_handle,
                cognitive_result
            )

            if execution_success:
                result.success = True
                result.message = "VLA task completed successfully"
                result.execution_time = time.time() - start_time
                result.plan = str(cognitive_result.get('action_plan', {}))
                goal_handle.succeed()
            else:
                result.message = "VLA task execution failed"
                goal_handle.abort()

        except Exception as e:
            self.get_logger().error(f'Exception during VLA execution: {str(e)}')
            result.message = f"Exception during VLA execution: {str(e)}"
            goal_handle.abort()

        return result

    def prepare_multimodal_input(self, goal_request):
        """Prepare multi-modal input from goal request and current sensor data."""
        multimodal_input = {
            'language': goal_request.task_description,
            'visual': self.latest_image,
            'context': goal_request.context
        }

        # Validate that we have the necessary input
        if not multimodal_input['language']:
            self.get_logger().error('No language input available')
            return None

        return multimodal_input

    def execute_cognitive_plan(self, goal_handle, cognitive_result):
        """Execute the plan generated by the cognitive system."""
        plan = cognitive_result.get('action_plan', {})
        steps = plan.get('plan', [])

        total_steps = len(steps)
        if total_steps == 0:
            self.get_logger().warn('No steps in cognitive plan')
            return True

        for i, step in enumerate(steps):
            # Publish feedback
            progress = (i / total_steps) * 100.0
            feedback_msg = VlaTask.Feedback()
            feedback_msg.current_step = i + 1
            feedback_msg.total_steps = total_steps
            feedback_msg.progress_percentage = progress
            feedback_msg.status_message = f"Executing step {i+1}/{total_steps}: {step.get('action', 'unknown')}"

            goal_handle.publish_feedback(feedback_msg)

            # Execute the individual step
            step_success = self.execute_individual_step(step)

            if not step_success:
                self.get_logger().error(f'Step {i+1} failed: {step}')
                return False

            # Small delay between steps to allow for processing
            time.sleep(0.1)

        return True

    def execute_individual_step(self, step):
        """Execute an individual step in the cognitive plan."""
        # This would interface with the appropriate ROS 2 services/actions
        # based on the step type
        action_type = step.get('action', '')

        self.get_logger().info(f'Executing step: {action_type}')

        # Simulate step execution
        time.sleep(0.5)

        # In real implementation, this would call the appropriate
        # service or action based on the step type
        return True

class VlaEngine:
    """Simplified VLA processing engine."""
    def __init__(self):
        # In real implementation, this would contain the full VLA pipeline
        pass

    def process_request(self, multimodal_input, task_description):
        """Process a multi-modal request and return a cognitive plan."""
        # This is a simplified example - in real implementation,
        # this would involve complex processing with LLMs, vision systems, etc.

        # Create a dummy plan for demonstration
        plan = {
            'plan': [
                {'step': 1, 'action': 'analyze_scene', 'description': 'Analyze the current scene'},
                {'step': 2, 'action': 'identify_target', 'description': 'Identify the target object'},
                {'step': 3, 'action': 'plan_approach', 'description': 'Plan approach to target'},
                {'step': 4, 'action': 'execute_action', 'description': 'Execute the requested action'},
                {'step': 5, 'action': 'verify_completion', 'description': 'Verify task completion'}
            ],
            'confidence': 0.9,
            'reasoning': 'Based on language command and visual input'
        }

        return {'action_plan': plan}
```

## Action Client with Advanced Features

### Asynchronous Action Client

```python
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from vla_msgs.action import HumanoidManipulation
from rclpy.executors import MultiThreadedExecutor
import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor

class AsyncHumanoidManipulationClient(Node):
    def __init__(self):
        super().__init__('async_humanoid_manipulation_client')
        self._action_client = ActionClient(
            self,
            HumanoidManipulation,
            'humanoid_manipulation'
        )

        # Thread pool for handling multiple concurrent goals
        self.executor = ThreadPoolExecutor(max_workers=4)

    async def send_goal_async(self, object_name, action_type, target_location=""):
        """Send a goal asynchronously."""
        # Wait for the action server to be available
        while not self._action_client.wait_for_server(timeout_sec=1.0):
            self.get_logger().info('Action server not available, waiting...')

        # Create the goal message
        goal_msg = HumanoidManipulation.Goal()
        goal_msg.object_name = object_name
        goal_msg.action_type = action_type
        goal_msg.target_location = target_location

        # Send the goal
        self.get_logger().info(f'Sending goal asynchronously: {action_type} {object_name}')
        future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )

        # Wait for goal response
        goal_handle = await asyncio.wrap_future(future)

        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return None

        self.get_logger().info('Goal accepted, waiting for result...')

        # Get the result
        result_future = goal_handle.get_result_async()
        result = await asyncio.wrap_future(result_future)

        return result.result

    def feedback_callback(self, feedback_msg):
        """Handle feedback during execution."""
        feedback = feedback_msg.feedback
        self.get_logger().info(
            f'Async Feedback: {feedback.status_message} '
            f'(Progress: {feedback.progress_percentage:.1f}%)'
        )

    async def execute_multiple_goals(self):
        """Execute multiple goals concurrently."""
        goals = [
            ("red cup", "grasp", "counter"),
            ("book", "transport", "shelf"),
            ("pen", "inspect", "")
        ]

        # Create tasks for all goals
        tasks = [
            self.send_goal_async(obj, action, target)
            for obj, action, target in goals
        ]

        # Execute all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.get_logger().error(f'Goal {i} failed with exception: {result}')
            else:
                self.get_logger().info(f'Goal {i} result: Success={result.success}, Message={result.message}')

def main(args=None):
    rclpy.init(args=args)

    client = AsyncHumanoidManipulationClient()

    # Create multi-threaded executor
    executor = MultiThreadedExecutor()
    executor.add_node(client)

    # Run the async function in a separate thread
    def run_async_tasks():
        async def run():
            await client.execute_multiple_goals()

        rclpy.spin_until_future_complete(client, run())

    # Start the async tasks in a separate thread
    thread = threading.Thread(target=run_async_tasks)
    thread.start()

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        thread.join(timeout=1.0)
        client.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Error Handling and Recovery

### Robust Action Server with Recovery

```python
import rclpy
from rclpy.action import ActionServer
from rclpy.node import Node
from vla_msgs.action import HumanoidManipulation
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import MultiThreadedExecutor
import time
import random

class RobustManipulationServer(Node):
    def __init__(self):
        super().__init__('robust_manipulation_server')

        # Use a mutually exclusive callback group for state management
        callback_group = MutuallyExclusiveCallbackGroup()

        self._action_server = ActionServer(
            self,
            HumanoidManipulation,
            'robust_manipulation',
            execute_callback=self.execute_callback,
            callback_group=callback_group,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )

        # Robot interface and state tracking
        self.robot_interface = RobotInterface()
        self.current_task = None
        self.recovery_attempts = 0
        self.max_recovery_attempts = 3

    def goal_callback(self, goal_request):
        """Accept or reject goal requests based on current state."""
        if self.current_task is not None:
            self.get_logger().warn('Another task is currently executing, rejecting new goal')
            return GoalResponse.REJECT

        self.current_task = goal_request
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        """Handle cancel requests."""
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        """Execute the goal with error handling and recovery."""
        self.get_logger().info(f'Executing robust manipulation: {goal_handle.request.action_type} {goal_handle.request.object_name}')

        result = HumanoidManipulation.Result()
        result.success = False
        result.message = "Action failed after all recovery attempts"
        result.execution_time = 0.0

        start_time = time.time()
        self.recovery_attempts = 0

        try:
            # Main execution with recovery loop
            while self.recovery_attempts <= self.max_recovery_attempts:
                try:
                    # Execute the main task
                    success = self.execute_with_monitoring(goal_handle)

                    if success:
                        result.success = True
                        result.message = f"Successfully completed with {self.recovery_attempts} recovery attempts"
                        result.execution_time = time.time() - start_time
                        goal_handle.succeed()
                        return result

                    # If execution failed, check if we should attempt recovery
                    if self.recovery_attempts < self.max_recovery_attempts:
                        self.get_logger().info(f'Execution failed, attempting recovery ({self.recovery_attempts + 1}/{self.max_recovery_attempts})')
                        recovery_success = self.attempt_recovery(goal_handle)

                        if recovery_success:
                            self.recovery_attempts += 1
                            continue  # Retry the main execution
                        else:
                            self.get_logger().error('Recovery failed')
                            break
                    else:
                        break  # No more recovery attempts allowed

                except Exception as e:
                    self.get_logger().error(f'Exception during execution: {str(e)}')
                    if self.recovery_attempts < self.max_recovery_attempts:
                        recovery_success = self.attempt_recovery_from_exception(goal_handle, e)
                        if recovery_success:
                            self.recovery_attempts += 1
                            continue
                    break

        except Exception as e:
            self.get_logger().error(f'Fatal exception during execution: {str(e)}')
            result.message = f"Fatal error: {str(e)}"

        # If we get here, the task failed completely
        result.message = f"Action failed after {self.recovery_attempts} recovery attempts"
        goal_handle.abort()

        # Reset task tracking
        self.current_task = None

        return result

    def execute_with_monitoring(self, goal_handle):
        """Execute the task with continuous monitoring."""
        # Step 1: Navigate to object
        if not self.safe_execute_step(goal_handle, self.navigate_to_object, "Navigating", 10):
            return False

        # Step 2: Approach object
        if not self.safe_execute_step(goal_handle, self.approach_object, "Approaching", 30):
            return False

        # Step 3: Execute action
        action_success = False
        if goal_handle.request.action_type == 'grasp':
            action_success = self.safe_execute_step(goal_handle, self.grasp_object, "Grasping", 60)
        elif goal_handle.request.action_type == 'place':
            action_success = self.safe_execute_step(goal_handle, self.place_object, "Placing", 60)
        elif goal_handle.request.action_type == 'transport':
            # For transport, we need grasp -> navigate -> place
            if not self.safe_execute_step(goal_handle, self.grasp_object, "Grasping", 40):
                return False
            if not self.safe_execute_step(goal_handle, self.navigate_to_location, "Navigating to target", 60):
                return False
            action_success = self.safe_execute_step(goal_handle, self.place_object, "Placing", 80)
        else:
            action_success = self.safe_execute_step(goal_handle, self.inspect_object, "Inspecting", 80)

        if not action_success:
            return False

        # Step 4: Verify completion
        return self.safe_execute_step(goal_handle, self.verify_completion, "Verifying", 100)

    def safe_execute_step(self, goal_handle, step_function, step_name, base_progress):
        """Safely execute a step with monitoring."""
        try:
            # Publish feedback for the step
            feedback_msg = HumanoidManipulation.Feedback()
            feedback_msg.current_state = step_name.lower().replace(' ', '_')
            feedback_msg.progress_percentage = base_progress * 0.8  # 80% of the progress for this step
            feedback_msg.status_message = f"Executing {step_name.lower()}..."
            goal_handle.publish_feedback(feedback_msg)

            # Execute the step function
            success = step_function(goal_handle.request)

            # Update feedback with completion
            feedback_msg.progress_percentage = base_progress
            feedback_msg.status_message = f"Completed {step_name.lower()}"
            goal_handle.publish_feedback(feedback_msg)

            return success

        except Exception as e:
            self.get_logger().error(f'Error in {step_name}: {str(e)}')
            return False

    def attempt_recovery(self, goal_handle):
        """Attempt to recover from a failed execution."""
        self.get_logger().info('Attempting recovery...')

        # Recovery could involve:
        # 1. Returning to a safe position
        # 2. Re-assessing the situation
        # 3. Adjusting the approach
        # 4. Requesting human assistance (if available)

        # For simulation, just wait and return True
        time.sleep(1.0)
        return True

    def attempt_recovery_from_exception(self, goal_handle, exception):
        """Attempt to recover from a specific exception."""
        self.get_logger().info(f'Attempting recovery from exception: {type(exception).__name__}')

        # Different recovery strategies based on exception type
        if "navigation" in str(exception).lower():
            # If navigation failed, try a different path or approach
            return self.recovery_navigation(goal_handle)
        elif "grasp" in str(exception).lower():
            # If grasping failed, try a different grasp or approach
            return self.recovery_grasp(goal_handle)
        else:
            # General recovery
            return self.general_recovery(goal_handle)

    def recovery_navigation(self, goal_handle):
        """Recovery strategy for navigation failures."""
        self.get_logger().info('Recovery: Trying alternative navigation approach')
        # Implementation would try alternative navigation strategies
        time.sleep(0.5)
        return True

    def recovery_grasp(self, goal_handle):
        """Recovery strategy for grasping failures."""
        self.get_logger().info('Recovery: Trying alternative grasp approach')
        # Implementation would try alternative grasping strategies
        time.sleep(0.5)
        return True

    def general_recovery(self, goal_handle):
        """General recovery strategy."""
        self.get_logger().info('Recovery: General recovery procedure')
        # Implementation would perform general recovery
        time.sleep(0.5)
        return True

    # Placeholder methods for robot operations
    def navigate_to_object(self, request):
        # Simulate navigation
        time.sleep(1.0)
        return random.choice([True, True, True, True, False])  # 80% success rate

    def approach_object(self, request):
        time.sleep(0.5)
        return random.choice([True, True, True, True, False])

    def grasp_object(self, request):
        time.sleep(0.8)
        return random.choice([True, True, True, False])  # 75% success rate

    def place_object(self, request):
        time.sleep(0.8)
        return random.choice([True, True, True, True, False])

    def navigate_to_location(self, request):
        time.sleep(1.0)
        return random.choice([True, True, True, True, False])

    def inspect_object(self, request):
        time.sleep(0.6)
        return True

    def verify_completion(self, request):
        time.sleep(0.3)
        return True
```

## Integration with Isaac ROS

### Isaac ROS Action Server

```python
import rclpy
from rclpy.action import ActionServer
from rclpy.node import Node
from vla_msgs.action import HumanoidManipulation
from sensor_msgs.msg import Image, JointState
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import Float32MultiArray
import numpy as np

class IsaacROSManipulationServer(Node):
    def __init__(self):
        super().__init__('isaac_ros_manipulation_server')

        # Action server
        self._action_server = ActionServer(
            self,
            HumanoidManipulation,
            'isaac_manipulation',
            execute_callback=self.execute_callback
        )

        # Isaac ROS specific publishers/subscribers
        self.joint_command_pub = self.create_publisher(
            Float32MultiArray,
            '/isaac_joint_commands',
            10
        )

        self.ee_pose_pub = self.create_publisher(
            PoseStamped,
            '/isaac_ee_pose',
            10
        )

        # Robot state subscription
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        # Internal state
        self.current_joint_states = None
        self.isaac_interface = IsaacInterface()  # Interface to Isaac Sim/ROS components

    def joint_state_callback(self, msg):
        """Update current joint states."""
        self.current_joint_states = msg

    def execute_callback(self, goal_handle):
        """Execute manipulation using Isaac ROS components."""
        self.get_logger().info(f'Executing Isaac ROS manipulation: {goal_handle.request.action_type}')

        result = HumanoidManipulation.Result()
        result.success = False
        result.message = "Isaac manipulation failed"
        result.execution_time = 0.0

        start_time = time.time()

        try:
            # Use Isaac components for manipulation
            if goal_handle.request.action_type == 'grasp':
                success = self.isaac_grasp_object(goal_handle.request)
            elif goal_handle.request.action_type == 'place':
                success = self.isaac_place_object(goal_handle.request)
            elif goal_handle.request.action_type == 'transport':
                success = self.isaac_transport_object(goal_handle.request)
            elif goal_handle.request.action_type == 'inspect':
                success = self.isaac_inspect_object(goal_handle.request)
            else:
                result.message = f"Unsupported action type: {goal_handle.request.action_type}"
                goal_handle.abort()
                return result

            if success:
                result.success = True
                result.message = f"Isaac manipulation completed: {goal_handle.request.action_type}"
                result.execution_time = time.time() - start_time
                goal_handle.succeed()
            else:
                result.message = f"Isaac manipulation failed: {goal_handle.request.action_type}"
                goal_handle.abort()

        except Exception as e:
            self.get_logger().error(f'Exception in Isaac manipulation: {str(e)}')
            result.message = f"Isaac manipulation exception: {str(e)}"
            goal_handle.abort()

        return result

    def isaac_grasp_object(self, request):
        """Use Isaac components to grasp an object."""
        self.get_logger().info(f'Isaac grasping {request.object_name}')

        # Use Isaac's perception to locate the object
        object_pose = self.isaac_interface.locate_object(request.object_name)
        if object_pose is None:
            self.get_logger().error(f'Could not locate {request.object_name}')
            return False

        # Plan grasp using Isaac's manipulation planning
        grasp_plan = self.isaac_interface.plan_grasp(object_pose)
        if grasp_plan is None:
            self.get_logger().error('Could not plan grasp')
            return False

        # Execute grasp through Isaac's control interface
        success = self.isaac_interface.execute_grasp(grasp_plan)
        return success

    def isaac_place_object(self, request):
        """Use Isaac components to place an object."""
        self.get_logger().info(f'Isaac placing object at {request.target_location}')

        # Get target pose for placement
        target_pose = self.isaac_interface.get_location_pose(request.target_location)
        if target_pose is None:
            self.get_logger().error(f'Could not get pose for location: {request.target_location}')
            return False

        # Plan placement
        placement_plan = self.isaac_interface.plan_placement(target_pose)
        if placement_plan is None:
            self.get_logger().error('Could not plan placement')
            return False

        # Execute placement
        success = self.isaac_interface.execute_placement(placement_plan)
        return success

    def isaac_transport_object(self, request):
        """Use Isaac components to transport an object."""
        # Grasp the object
        if not self.isaac_grasp_object(request):
            return False

        # Navigate to target location
        if not self.navigate_to_location(request.target_location):
            # If navigation fails, try to safely place the object
            self.isaac_interface.emergency_place()
            return False

        # Place the object
        return self.isaac_place_object(request)

    def isaac_inspect_object(self, request):
        """Use Isaac components to inspect an object."""
        self.get_logger().info(f'Isaac inspecting {request.object_name}')

        # Locate the object
        object_pose = self.isaac_interface.locate_object(request.object_name)
        if object_pose is None:
            self.get_logger().error(f'Could not locate {request.object_name}')
            return False

        # Plan inspection trajectory
        inspection_plan = self.isaac_interface.plan_inspection(object_pose)
        if inspection_plan is None:
            self.get_logger().error('Could not plan inspection')
            return False

        # Execute inspection
        success = self.isaac_interface.execute_inspection(inspection_plan)
        return success

class IsaacInterface:
    """Interface to Isaac Sim/ROS components."""
    def __init__(self):
        # In real implementation, this would connect to Isaac Sim/ROS components
        pass

    def locate_object(self, object_name):
        """Locate an object using Isaac's perception system."""
        # In real implementation, this would interface with Isaac's perception
        # For simulation, return a dummy pose
        from geometry_msgs.msg import Pose
        dummy_pose = Pose()
        dummy_pose.position.x = 1.0
        dummy_pose.position.y = 0.5
        dummy_pose.position.z = 0.8
        dummy_pose.orientation.w = 1.0
        return dummy_pose

    def plan_grasp(self, object_pose):
        """Plan a grasp using Isaac's manipulation planning."""
        # In real implementation, this would use Isaac's manipulation planning
        return {"pose": object_pose, "grasp_type": "top_grasp"}

    def execute_grasp(self, grasp_plan):
        """Execute a grasp using Isaac's control system."""
        # In real implementation, this would execute the grasp through Isaac
        time.sleep(1.0)  # Simulate execution time
        return True  # Simulate success

    def get_location_pose(self, location_name):
        """Get the pose for a named location."""
        # In real implementation, this would look up the location in a map
        from geometry_msgs.msg import Pose
        dummy_pose = Pose()
        dummy_pose.position.x = 0.0
        dummy_pose.position.y = 0.0
        dummy_pose.position.z = 0.8
        dummy_pose.orientation.w = 1.0
        return dummy_pose

    def plan_placement(self, target_pose):
        """Plan a placement action."""
        return {"target_pose": target_pose}

    def execute_placement(self, placement_plan):
        """Execute a placement action."""
        time.sleep(1.0)  # Simulate execution time
        return True  # Simulate success

    def plan_inspection(self, object_pose):
        """Plan an inspection trajectory."""
        return {"object_pose": object_pose, "view_points": []}

    def execute_inspection(self, inspection_plan):
        """Execute an inspection."""
        time.sleep(1.0)  # Simulate execution time
        return True  # Simulate success

    def emergency_place(self):
        """Emergency placement if transport fails."""
        time.sleep(0.5)  # Simulate emergency action
        return True
```

## Testing and Validation

### Action Server Testing

```python
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from vla_msgs.action import HumanoidManipulation
import time
import unittest
from rclpy.executors import SingleThreadedExecutor

class TestHumanoidManipulationClient(Node):
    def __init__(self):
        super().__init__('test_humanoid_manipulation_client')
        self._action_client = ActionClient(
            self,
            HumanoidManipulation,
            'humanoid_manipulation'
        )
        self.test_results = []

    def send_test_goals(self):
        """Send various test goals to validate the action server."""
        test_cases = [
            ("red cup", "grasp", ""),
            ("book", "place", "shelf"),
            ("pen", "transport", "desk"),
            ("plant", "inspect", "")
        ]

        for obj, action, target in test_cases:
            self.get_logger().info(f'Running test: {action} {obj} at {target}')
            result = self.send_single_goal(obj, action, target)
            self.test_results.append({
                'object': obj,
                'action': action,
                'target': target,
                'result': result
            })

    def send_single_goal(self, object_name, action_type, target_location):
        """Send a single goal and wait for completion."""
        # Wait for the action server
        if not self._action_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Action server not available')
            return False

        # Create goal
        goal_msg = HumanoidManipulation.Goal()
        goal_msg.object_name = object_name
        goal_msg.action_type = action_type
        goal_msg.target_location = target_location

        # Send goal
        future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )

        # Wait for response
        rclpy.spin_until_future_complete(self, future)
        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return False

        # Get result
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        result = result_future.result().result

        self.get_logger().info(f'Test result: Success={result.success}, Message={result.message}')
        return result.success

    def feedback_callback(self, feedback_msg):
        """Handle feedback during testing."""
        feedback = feedback_msg.feedback
        self.get_logger().debug(f'Test feedback: {feedback.status_message} ({feedback.progress_percentage:.1f}%)')

def main(args=None):
    rclpy.init(args=args)

    test_client = TestHumanoidManipulationClient()

    # Run tests
    test_client.send_test_goals()

    # Print test summary
    print("\nTest Results Summary:")
    print("-" * 50)
    for i, test in enumerate(test_client.test_results):
        status = "PASS" if test['result'] else "FAIL"
        print(f"{i+1}. {test['action']} {test['object']} at {test['target']}: {status}")

    # Calculate pass rate
    total_tests = len(test_client.test_results)
    passed_tests = sum(1 for test in test_client.test_results if test['result'])
    pass_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0

    print("-" * 50)
    print(f"Total tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Pass rate: {pass_rate:.1f}%")

    test_client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

These examples demonstrate various aspects of ROS 2 action servers and clients specifically designed for Vision-Language-Action systems in humanoid robotics. They include:

1. Basic action server/client implementations
2. Perception-enhanced action servers
3. VLA-specific coordination examples
4. Asynchronous client implementations
5. Error handling and recovery strategies
6. Isaac ROS integration
7. Testing and validation approaches

The examples show how to properly structure action servers and clients to handle the complex, multi-modal nature of VLA systems while maintaining good ROS 2 practices for error handling, feedback, and cancellation.