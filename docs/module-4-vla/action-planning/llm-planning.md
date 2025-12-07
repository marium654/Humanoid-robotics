---
sidebar_position: 1
---

# LLM-Based Cognitive Planning

## Overview

Large Language Models (LLMs) have emerged as powerful tools for cognitive planning in robotics, enabling humanoid robots to understand complex tasks, reason about their environment, and generate sophisticated action sequences. This approach leverages the reasoning capabilities of LLMs to bridge high-level goals with low-level robot actions.

## Cognitive Planning Architecture

### LLM Integration Framework

```mermaid
graph TD
    A[High-Level Goal] --> B(Natural Language Processing)
    B --> C(LLM Reasoning)
    C --> D(Task Decomposition)
    D --> E(Action Sequencing)
    E --> F(Robot Execution)
    G[Environment Feedback] --> C
    F --> G
```

### Core Components

#### 1. Goal Parser
Interprets high-level goals and decomposes them into manageable subtasks:

```python
class GoalParser:
    def __init__(self):
        self.subtask_templates = {
            "clean_room": [
                "identify_dirty_objects",
                "plan_cleaning_sequence",
                "execute_cleaning_actions"
            ],
            "serve_drink": [
                "locate_beverage",
                "navigate_to_location",
                "grasp_beverage",
                "navigate_to_person",
                "serve_beverage"
            ],
            "find_object": [
                "understand_object_description",
                "search_in_likely_locations",
                "identify_object",
                "report_location"
            ]
        }

    def parse_goal(self, goal_description):
        # Identify goal type based on keywords
        goal_type = self.identify_goal_type(goal_description)

        # Get subtask decomposition
        subtasks = self.subtask_templates.get(goal_type, self.generate_subtasks(goal_description))

        return {
            'goal_type': goal_type,
            'subtasks': subtasks,
            'original_goal': goal_description
        }

    def identify_goal_type(self, goal_description):
        # Simple keyword-based classification
        goal_description_lower = goal_description.lower()

        if any(keyword in goal_description_lower for keyword in ["clean", "tidy", "organize"]):
            return "clean_room"
        elif any(keyword in goal_description_lower for keyword in ["serve", "bring", "get"]):
            return "serve_drink"
        elif any(keyword in goal_description_lower for keyword in ["find", "locate", "look for"]):
            return "find_object"
        else:
            return "generic"
```

#### 2. LLM Planner
Uses large language models for cognitive reasoning and task planning:

```python
import openai
import json
from typing import Dict, List, Any

class LLMPlanner:
    def __init__(self, model_name="gpt-4"):
        self.model_name = model_name
        self.client = openai.OpenAI()  # Assuming OpenAI API

    def plan_task(self, goal_description: str, environment_state: Dict[str, Any]) -> Dict[str, Any]:
        # Construct the prompt for the LLM
        prompt = self.construct_planning_prompt(goal_description, environment_state)

        # Call the LLM
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000
        )

        # Parse the response
        plan = self.parse_llm_response(response.choices[0].message.content)

        return plan

    def construct_planning_prompt(self, goal_description: str, environment_state: Dict[str, Any]) -> str:
        prompt = f"""
        You are an intelligent planning system for a humanoid robot. Your task is to generate a detailed action plan to achieve the given goal.

        Goal: {goal_description}

        Current Environment State:
        {json.dumps(environment_state, indent=2)}

        Please provide a detailed action plan in the following format:
        {{
            "plan": [
                {{
                    "step": 1,
                    "action": "action_description",
                    "parameters": {{"param1": "value1", "param2": "value2"}},
                    "reasoning": "why this action is needed",
                    "expected_outcome": "what should happen after this action"
                }}
            ],
            "estimated_steps": number,
            "potential_obstacles": ["obstacle1", "obstacle2"],
            "safety_considerations": ["consideration1", "consideration2"]
        }}

        The plan should be executable by a humanoid robot with basic navigation, manipulation, and interaction capabilities.
        """

        return prompt

    def get_system_prompt(self) -> str:
        return """
        You are an expert robotic planning system. Generate detailed, executable plans for humanoid robots.
        Consider the physical constraints of humanoid robots, safety requirements, and environmental factors.
        Each action should be specific enough for a robot to execute but high-level enough to be meaningful.
        """

    def parse_llm_response(self, response: str) -> Dict[str, Any]:
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1

            if start_idx != -1 and end_idx != 0:
                json_str = response[start_idx:end_idx]
                plan = json.loads(json_str)
                return plan
            else:
                # If no JSON found, create a simple plan
                return {
                    "plan": [{"step": 1, "action": response, "parameters": {}}],
                    "estimated_steps": 1,
                    "potential_obstacles": [],
                    "safety_considerations": []
                }
        except json.JSONDecodeError:
            # If JSON parsing fails, return a simple structure
            return {
                "plan": [{"step": 1, "action": response, "parameters": {}}],
                "estimated_steps": 1,
                "potential_obstacles": [],
                "safety_considerations": []
            }
```

#### 3. Action Executor
Translates LLM-generated plans into executable robot actions:

```python
import asyncio
from enum import Enum

class ExecutionStatus(Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    PARTIAL_SUCCESS = "partial_success"
    NEEDS_ADAPTATION = "needs_adaptation"

class ActionExecutor:
    def __init__(self):
        self.robot_interface = RobotInterface()
        self.perception_system = PerceptionSystem()
        self.navigation_system = NavigationSystem()
        self.manipulation_system = ManipulationSystem()

    async def execute_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        results = []
        current_state = await self.get_current_state()

        for step in plan.get('plan', []):
            result = await self.execute_step(step, current_state)
            results.append(result)

            # Update current state after each step
            current_state = await self.get_current_state()

            # Check if plan needs adaptation
            if result['status'] == ExecutionStatus.NEEDS_ADAPTATION:
                break

        return {
            'results': results,
            'overall_status': self.determine_overall_status(results),
            'completed_steps': len([r for r in results if r['status'] == ExecutionStatus.SUCCESS])
        }

    async def execute_step(self, step: Dict[str, Any], current_state: Dict[str, Any]) -> Dict[str, Any]:
        action_type = step.get('action', '').lower()

        try:
            if 'navigate' in action_type or 'go to' in action_type:
                return await self.execute_navigation_step(step)
            elif 'grasp' in action_type or 'pick up' in action_type:
                return await self.execute_manipulation_step(step)
            elif 'move' in action_type:
                return await self.execute_movement_step(step)
            else:
                # Default to a generic action handler
                return await self.execute_generic_step(step)
        except Exception as e:
            return {
                'step': step.get('step'),
                'status': ExecutionStatus.FAILURE,
                'error': str(e),
                'reasoning': step.get('reasoning', '')
            }

    async def execute_navigation_step(self, step: Dict[str, Any]) -> Dict[str, Any]:
        target_location = step['parameters'].get('location')

        if not target_location:
            return {
                'step': step.get('step'),
                'status': ExecutionStatus.FAILURE,
                'error': 'No target location specified',
                'reasoning': step.get('reasoning', '')
            }

        # Convert location to coordinates
        target_coords = await self.get_coordinates_for_location(target_location)

        if not target_coords:
            return {
                'step': step.get('step'),
                'status': ExecutionStatus.FAILURE,
                'error': f'Could not find coordinates for location: {target_location}',
                'reasoning': step.get('reasoning', '')
            }

        # Execute navigation
        nav_result = await self.navigation_system.navigate_to(target_coords)

        return {
            'step': step.get('step'),
            'status': ExecutionStatus.SUCCESS if nav_result['success'] else ExecutionStatus.FAILURE,
            'result': nav_result,
            'reasoning': step.get('reasoning', '')
        }

    async def execute_manipulation_step(self, step: Dict[str, Any]) -> Dict[str, Any]:
        target_object = step['parameters'].get('object')

        if not target_object:
            return {
                'step': step.get('step'),
                'status': ExecutionStatus.FAILURE,
                'error': 'No target object specified',
                'reasoning': step.get('reasoning', '')
            }

        # Locate the object
        object_pose = await self.perception_system.locate_object(target_object)

        if not object_pose:
            return {
                'step': step.get('step'),
                'status': ExecutionStatus.FAILURE,
                'error': f'Could not locate object: {target_object}',
                'reasoning': step.get('reasoning', '')
            }

        # Execute manipulation
        manipulation_result = await self.manipulation_system.grasp_object(object_pose)

        return {
            'step': step.get('step'),
            'status': ExecutionStatus.SUCCESS if manipulation_result['success'] else ExecutionStatus.FAILURE,
            'result': manipulation_result,
            'reasoning': step.get('reasoning', '')
        }

    async def get_current_state(self) -> Dict[str, Any]:
        # Get current robot state, environment state, etc.
        return {
            'robot_position': await self.robot_interface.get_position(),
            'robot_orientation': await self.robot_interface.get_orientation(),
            'battery_level': await self.robot_interface.get_battery_level(),
            'detected_objects': await self.perception_system.get_detected_objects(),
            'navigable_locations': await self.navigation_system.get_known_locations()
        }

    def determine_overall_status(self, results: List[Dict[str, Any]]) -> str:
        if all(r['status'] == ExecutionStatus.SUCCESS for r in results):
            return ExecutionStatus.SUCCESS.value
        elif any(r['status'] == ExecutionStatus.FAILURE for r in results):
            return ExecutionStatus.FAILURE.value
        else:
            return ExecutionStatus.PARTIAL_SUCCESS.value
```

## LLM-ROS Integration

### ROS 2 Interface for LLM Planning

```python
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from std_msgs.msg import String
from geometry_msgs.msg import Pose
from sensor_msgs.msg import Image
from llm_planning_msgs.action import PlanAndExecute

class LLMPlanningNode(Node):
    def __init__(self):
        super().__init__('llm_planning_node')

        # Initialize LLM planner
        self.llm_planner = LLMPlanner()
        self.action_executor = ActionExecutor()

        # Create action server
        self._plan_and_execute_server = ActionServer(
            self,
            PlanAndExecute,
            'plan_and_execute',
            self.execute_plan_callback
        )

        # Subscriptions for environment state
        self.perception_sub = self.create_subscription(
            String,
            '/perception_objects',
            self.perception_callback,
            10
        )

        self.odom_sub = self.create_subscription(
            String,
            '/robot_state',
            self.robot_state_callback,
            10
        )

        # Store current environment state
        self.current_environment_state = {}

    def perception_callback(self, msg):
        # Update environment state with perception data
        import json
        try:
            perception_data = json.loads(msg.data)
            self.current_environment_state['objects'] = perception_data
        except json.JSONDecodeError:
            self.get_logger().warn('Failed to parse perception data')

    def robot_state_callback(self, msg):
        # Update environment state with robot state
        import json
        try:
            robot_state = json.loads(msg.data)
            self.current_environment_state['robot_state'] = robot_state
        except json.JSONDecodeError:
            self.get_logger().warn('Failed to parse robot state')

    async def execute_plan_callback(self, goal_handle):
        self.get_logger().info(f'Executing plan for goal: {goal_handle.request.goal_description}')

        # Get current environment state
        environment_state = self.current_environment_state.copy()

        # Generate plan using LLM
        plan = self.llm_planner.plan_task(
            goal_handle.request.goal_description,
            environment_state
        )

        # Execute the plan
        execution_result = await self.action_executor.execute_plan(plan)

        # Create result message
        result = PlanAndExecute.Result()
        result.success = execution_result['overall_status'] == 'success'
        result.completed_steps = execution_result['completed_steps']
        result.total_steps = len(plan.get('plan', []))
        result.message = f"Plan execution completed with status: {execution_result['overall_status']}"

        goal_handle.succeed()
        return result

def main(args=None):
    rclpy.init(args=args)

    llm_planning_node = LLMPlanningNode()

    try:
        rclpy.spin(llm_planning_node)
    except KeyboardInterrupt:
        pass
    finally:
        llm_planning_node.destroy_node()
        rclpy.shutdown()
```

## Prompt Engineering for Robotics

### Specialized Prompts

```python
class RobotPlanningPrompts:
    @staticmethod
    def get_task_decomposition_prompt(goal, environment_state):
        return f"""
        You are a task decomposition expert for humanoid robots. Decompose the following goal into a sequence of executable subtasks.

        Goal: {goal}

        Environment State:
        {environment_state}

        Decompose this goal into 3-7 high-level subtasks that a humanoid robot can execute.
        Each subtask should be:
        1. Specific and actionable
        2. Sequentially logical
        3. Appropriate for a humanoid robot's capabilities
        4. Include necessary preconditions and expected outcomes

        Return in JSON format:
        {{
            "subtasks": [
                {{
                    "id": 1,
                    "description": "subtask description",
                    "preconditions": ["condition1", "condition2"],
                    "expected_outcome": "what should be achieved",
                    "robot_capabilities_needed": ["capability1", "capability2"]
                }}
            ]
        }}
        """

    @staticmethod
    def get_safety_aware_planning_prompt(task, environment_state):
        return f"""
        Generate a safe action plan for: {task}

        Environment: {environment_state}

        Consider safety constraints:
        1. Collision avoidance with humans and obstacles
        2. Stable manipulation of objects
        3. Safe navigation speeds
        4. Emergency stop procedures
        5. Human-aware behavior

        Provide a detailed plan with safety considerations for each step.
        """

    @staticmethod
    def get_multi_modal_integration_prompt(task, visual_info, spatial_info):
        return f"""
        Integrate visual and spatial information to plan: {task}

        Visual Information: {visual_info}
        Spatial Information: {spatial_info}

        Create a plan that leverages both visual perception and spatial reasoning.
        Consider how visual cues inform navigation and manipulation decisions.
        """
```

## Context Management

### Memory-Augmented Planning

```python
class ContextualPlanner:
    def __init__(self, max_context_length=100):
        self.max_context_length = max_context_length
        self.interaction_history = []
        self.object_memory = {}
        self.location_memory = {}
        self.user_preferences = {}

    def update_context(self, new_context):
        # Add new interaction to history
        self.interaction_history.append(new_context)

        # Maintain context window
        if len(self.interaction_history) > self.max_context_length:
            self.interaction_history = self.interaction_history[-self.max_context_length:]

        # Update object and location memories
        self.update_object_memory(new_context.get('objects', []))
        self.update_location_memory(new_context.get('locations', []))

    def update_object_memory(self, objects):
        for obj in objects:
            obj_id = obj.get('id') or obj.get('name')
            if obj_id:
                self.object_memory[obj_id] = {
                    'last_seen': obj.get('location'),
                    'properties': obj.get('properties', {}),
                    'usage_count': self.object_memory.get(obj_id, {}).get('usage_count', 0) + 1
                }

    def update_location_memory(self, locations):
        for loc in locations:
            loc_name = loc.get('name')
            if loc_name:
                self.location_memory[loc_name] = {
                    'coordinates': loc.get('coordinates'),
                    'object_types': loc.get('object_types', []),
                    'visited_count': self.location_memory.get(loc_name, {}).get('visited_count', 0) + 1
                }

    def get_context_for_planning(self, current_goal):
        # Compile relevant context for the current planning task
        return {
            'recent_interactions': self.interaction_history[-5:],  # Last 5 interactions
            'relevant_objects': self.get_relevant_objects(current_goal),
            'known_locations': self.location_memory,
            'user_preferences': self.user_preferences,
            'current_goal': current_goal
        }

    def get_relevant_objects(self, goal):
        # Identify objects relevant to the current goal
        relevant = []
        goal_lower = goal.lower()

        for obj_id, obj_info in self.object_memory.items():
            if obj_id.lower() in goal_lower or any(prop.lower() in goal_lower for prop in obj_info.get('properties', [])):
                relevant.append({
                    'id': obj_id,
                    'info': obj_info
                })

        return relevant

    def plan_with_context(self, goal, environment_state):
        # Get contextual information
        context = self.get_context_for_planning(goal)

        # Enhance environment state with context
        enhanced_state = environment_state.copy()
        enhanced_state['context'] = context

        # Generate plan using contextual information
        llm_planner = LLMPlanner()
        plan = llm_planner.plan_task(goal, enhanced_state)

        return plan
```

## Adaptive Planning

### Plan Refinement and Adaptation

```python
class AdaptivePlanner:
    def __init__(self):
        self.execution_monitor = ExecutionMonitor()
        self.plan_refiner = PlanRefiner()
        self.failure_predictor = FailurePredictor()

    def execute_with_adaptation(self, initial_plan, environment_state):
        current_plan = initial_plan
        execution_log = []

        for step_idx, step in enumerate(current_plan.get('plan', [])):
            # Monitor execution
            monitor_result = self.execution_monitor.monitor_step(step, environment_state)

            if monitor_result['needs_adaptation']:
                # Refine the plan based on new information
                current_plan = self.plan_refiner.refine_plan(
                    current_plan,
                    step_idx,
                    monitor_result['feedback']
                )

                # Update step with refined version
                step = current_plan['plan'][step_idx]

            # Execute the step
            step_result = self.execute_single_step(step, environment_state)
            execution_log.append(step_result)

            # Update environment state
            environment_state = self.update_environment_state(
                environment_state,
                step_result
            )

            # Check for failures and adapt if necessary
            if step_result['status'] == 'failure':
                recovery_plan = self.generate_recovery_plan(
                    step,
                    step_result['error'],
                    environment_state
                )

                if recovery_plan:
                    recovery_result = self.execute_plan(recovery_plan, environment_state)
                    if recovery_result['success']:
                        continue  # Continue with original plan
                    else:
                        # Plan might need major revision
                        return self.handle_major_failure(
                            initial_plan,
                            execution_log,
                            environment_state
                        )

        return {
            'success': all(log['status'] == 'success' for log in execution_log),
            'execution_log': execution_log,
            'final_state': environment_state
        }

    def generate_recovery_plan(self, failed_step, error, environment_state):
        # Generate a plan to recover from the specific failure
        recovery_prompt = f"""
        The following step failed: {failed_step}
        Error: {error}
        Environment State: {environment_state}

        Generate a recovery plan to overcome this failure and continue with the original task.
        """

        # Use LLM to generate recovery plan
        llm_planner = LLMPlanner()
        recovery_plan = llm_planner.plan_task(recovery_prompt, environment_state)

        return recovery_plan

class ExecutionMonitor:
    def __init__(self):
        self.progress_threshold = 0.7  # Minimum progress for successful execution

    def monitor_step(self, step, environment_state):
        # Check if the step is progressing as expected
        expected_outcome = step.get('expected_outcome', '')

        # Compare expected vs actual state changes
        actual_changes = self.get_actual_state_changes(environment_state)

        # Calculate progress
        progress = self.calculate_progress(expected_outcome, actual_changes)

        needs_adaptation = progress < self.progress_threshold

        return {
            'needs_adaptation': needs_adaptation,
            'progress': progress,
            'feedback': {
                'expected': expected_outcome,
                'actual': actual_changes,
                'deviation': abs(progress - self.progress_threshold)
            }
        }

    def get_actual_state_changes(self, environment_state):
        # Get actual state changes from sensors and robot feedback
        # This would interface with perception and robot state systems
        return {}

    def calculate_progress(self, expected_outcome, actual_changes):
        # Calculate how well the actual changes match expected outcome
        # This is a simplified implementation
        return 1.0  # Placeholder
```

## Integration with Isaac Sim

### Simulation-Based Planning Validation

```python
class SimulatedPlanningValidator:
    def __init__(self, isaac_sim_env):
        self.sim_env = isaac_sim_env
        self.llm_planner = LLMPlanner()

    def validate_plan_in_simulation(self, goal_description):
        # Generate plan using LLM
        environment_state = self.sim_env.get_current_state()
        plan = self.llm_planner.plan_task(goal_description, environment_state)

        # Execute plan in simulation
        simulation_result = self.sim_env.execute_plan(plan)

        # Evaluate success
        success_metrics = self.evaluate_simulation_success(
            plan,
            simulation_result,
            goal_description
        )

        return {
            'plan': plan,
            'simulation_result': simulation_result,
            'success_metrics': success_metrics,
            'suggested_improvements': self.get_suggested_improvements(success_metrics)
        }

    def evaluate_simulation_success(self, plan, sim_result, goal_description):
        # Evaluate how well the plan achieved the goal in simulation
        return {
            'task_completion': self.calculate_task_completion(sim_result, goal_description),
            'efficiency': self.calculate_efficiency(plan, sim_result),
            'safety_compliance': self.check_safety_compliance(sim_result),
            'resource_utilization': self.calculate_resource_use(sim_result)
        }

    def get_suggested_improvements(self, success_metrics):
        # Analyze success metrics to suggest plan improvements
        suggestions = []

        if success_metrics['efficiency'] < 0.5:
            suggestions.append("Plan efficiency could be improved with better action sequencing")

        if success_metrics['safety_compliance'] < 0.9:
            suggestions.append("Safety constraints should be emphasized more in planning")

        return suggestions
```

## Performance Optimization

### Efficient LLM Usage

```python
import asyncio
import threading
from functools import lru_cache

class EfficientLLMPlanner:
    def __init__(self, model_name="gpt-3.5-turbo"):
        self.model_name = model_name
        self.client = openai.OpenAI()
        self.cache = {}
        self.cache_lock = threading.Lock()

    @lru_cache(maxsize=128)
    def cached_plan_task(self, goal_hash, env_hash):
        # Generate plan using LLM with caching
        pass

    async def plan_with_timeout(self, goal_description, environment_state, timeout=30):
        # Plan with timeout to prevent long-running requests
        try:
            # Use asyncio.wait_for to implement timeout
            plan = await asyncio.wait_for(
                self.async_plan_task(goal_description, environment_state),
                timeout=timeout
            )
            return plan
        except asyncio.TimeoutError:
            return self.generate_fallback_plan(goal_description, environment_state)

    async def async_plan_task(self, goal_description, environment_state):
        # Asynchronous planning task
        loop = asyncio.get_event_loop()

        # Run the blocking LLM call in a thread pool
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = loop.run_in_executor(
                executor,
                self.sync_plan_task,
                goal_description,
                environment_state
            )
            return await future

    def sync_plan_task(self, goal_description, environment_state):
        # Synchronous planning task (runs in thread pool)
        prompt = self.construct_planning_prompt(goal_description, environment_state)

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000
        )

        return self.parse_llm_response(response.choices[0].message.content)

    def generate_fallback_plan(self, goal_description, environment_state):
        # Generate a simple fallback plan when LLM is unavailable
        return {
            "plan": [
                {
                    "step": 1,
                    "action": "navigate_to_object",
                    "parameters": {"object_type": "unknown"},
                    "reasoning": "Fallback plan due to planning timeout"
                }
            ],
            "estimated_steps": 1,
            "potential_obstacles": ["LLM unresponsive"],
            "safety_considerations": ["Proceed with caution"]
        }
```

## Next Steps

After implementing LLM-based cognitive planning, proceed to:
- [Multi-Modal Interaction](./multi-modal.md)
- [Capstone Architecture](../capstone/architecture.md)
- [VLA Integration](../vision-language/foundations.md)

## Cross-References

- [ROS 2 Architecture](../../module-1-ros2/concepts/architecture.md) - Understanding ROS 2 communication for planning systems
- [Perception Integration](../../module-3-ai-brain/perception/pipelines.md) - Combining LLM planning with perception data
- [Navigation Systems](../../module-3-ai-brain/navigation/nav2-setup.md) - Integrating LLM planning with navigation
- [Voice-to-Action Pipeline](../vision-language/voice-to-action.md) - Connecting LLM planning with voice commands
- [Multi-Modal Interaction](./multi-modal.md) - Integrating LLM planning with multi-modal systems
- [Capstone Architecture](../capstone/architecture.md) - LLM planning in the complete VLA system