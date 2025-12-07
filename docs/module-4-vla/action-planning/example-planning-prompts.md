---
sidebar_position: 3
---

# Example Planning Prompts

## Overview

This document provides practical examples of planning prompts used in Vision-Language-Action (VLA) systems. These prompts are designed to work with Large Language Models (LLMs) to generate effective action plans for humanoid robots.

## Basic Task Planning Prompts

### Simple Navigation Task

```python
def simple_navigation_prompt(target_location):
    return f"""
    The robot needs to navigate to {target_location}. Generate a simple navigation plan.

    Environment: The robot is in a typical indoor environment with standard furniture and obstacles.
    Robot Capabilities: Basic navigation, obstacle avoidance, localization.

    Provide a plan with the following structure:
    1. Check current position
    2. Plan path to {target_location}
    3. Execute navigation
    4. Confirm arrival

    Response format:
    {{
        "plan": [
            {{"step": 1, "action": "check_position", "description": "Verify current robot position"}},
            {{"step": 2, "action": "plan_path", "description": "Calculate path to {target_location}"}},
            {{"step": 3, "action": "navigate", "description": "Move to {target_location}"}},
            {{"step": 4, "action": "confirm_arrival", "description": "Verify arrival at {target_location}"}}
        ],
        "estimated_time": "X minutes",
        "safety_considerations": ["avoid obstacles", "maintain safe speed"]
    }}
    """
```

### Object Manipulation Task

```python
def object_manipulation_prompt(object_name, target_location):
    return f"""
    The robot needs to pick up the {object_name} and place it at {target_location}.

    Current State: Robot is at position X, {object_name} is at location Y, target location is {target_location}.
    Environment: Indoor environment with standard furniture.
    Object Properties: {object_name} is a typical household object of standard size and weight.

    Generate a detailed manipulation plan including:
    1. Navigate to object location
    2. Identify and approach object
    3. Grasp object safely
    4. Transport to target location
    5. Place object at target location
    6. Return to default position (if needed)

    Response format:
    {{
        "plan": [
            {{"step": 1, "action": "navigate", "parameters": {{"destination": "object_location"}}, "description": "Move to {object_name} location"}},
            {{"step": 2, "action": "identify_object", "parameters": {{"object": "{object_name}"}}, "description": "Locate and verify {object_name}"}},
            {{"step": 3, "action": "approach_object", "parameters": {{"distance": "grasping_distance"}}, "description": "Position robot for grasping"}},
            {{"step": 4, "action": "grasp_object", "parameters": {{"object": "{object_name}"}}, "description": "Grasp the {object_name}"}},
            {{"step": 5, "action": "transport", "parameters": {{"destination": "{target_location}"}}, "description": "Move to {target_location} with {object_name}"}},
            {{"step": 6, "action": "place_object", "parameters": {{"object": "{object_name}", "location": "{target_location}"}}, "description": "Place {object_name} at {target_location}"}},
            {{"step": 7, "action": "return", "parameters": {{"destination": "default_position"}}, "description": "Return to default position"}}
        ],
        "estimated_time": "X minutes",
        "safety_considerations": ["secure grasp", "stable transport", "safe placement"],
        "required_equipment": ["gripper", "object detection system"]
    }}
    """
```

## Complex Multi-Step Planning Prompts

### Room Cleaning Task

```python
def room_cleaning_prompt(room_description):
    return f"""
    The robot needs to clean {room_description}. This is a complex task requiring multiple subtasks.

    Environment: {room_description} with typical furniture and items that might need organizing.
    Robot Capabilities: Navigation, object detection, grasping, transportation, basic cleaning actions.
    Available Tools: Gripper, cleaning implement (if needed).

    Break down the cleaning task into logical subtasks:
    1. Survey the room and identify items that need attention
    2. Plan the cleaning sequence efficiently
    3. Execute cleaning actions
    4. Verify completion

    Considerations:
    - Prioritize safety (don't move fragile items unnecessarily)
    - Optimize path for efficiency
    - Handle different object types appropriately
    - Maintain awareness of human presence

    Response format:
    {{
        "high_level_tasks": [
            "survey_environment",
            "classify_objects",
            "plan_cleaning_sequence",
            "execute_cleaning",
            "verify_completion"
        ],
        "detailed_plan": [
            {{"task": "survey_environment", "steps": [
                {{"step": 1, "action": "navigate_to_center", "description": "Move to center of room for 360° scan"}},
                {{"step": 2, "action": "detect_objects", "description": "Identify all objects in room"}},
                {{"step": 3, "action": "classify_items", "description": "Categorize items by type and required action"}}
            ]}},
            {{"task": "classify_objects", "steps": [
                {{"step": 1, "action": "identify_misplaced_items", "description": "Find items not in designated locations"}},
                {{"step": 2, "action": "identify_trash", "description": "Find items to be discarded"}},
                {{"step": 3, "action": "identify_furniture_to_clean", "description": "Identify surfaces that need cleaning"}}
            ]}},
            {{"task": "plan_cleaning_sequence", "steps": [
                {{"step": 1, "action": "prioritize_tasks", "description": "Order tasks by importance and efficiency"}},
                {{"step": 2, "action": "optimize_path", "description": "Plan efficient route through room"}},
                {{"step": 3, "action": "allocate_resources", "description": "Assign robot capabilities to tasks"}}
            ]}},
            {{"task": "execute_cleaning", "steps": [
                {{"step": 1, "action": "transport_misplaced_items", "description": "Move items to correct locations"}},
                {{"step": 2, "action": "collect_trash", "description": "Gather and dispose of waste"}},
                {{"step": 3, "action": "clean_surfaces", "description": "Clean identified surfaces if robot has cleaning capability"}}
            ]}},
            {{"task": "verify_completion", "steps": [
                {{"step": 1, "action": "re-scan_room", "description": "Verify cleaning completion"}},
                {{"step": 2, "action": "report_status", "description": "Provide cleaning status report"}}
            ]}}
        ],
        "estimated_time": "X minutes",
        "safety_considerations": ["avoid fragile items", "maintain safe speeds", "awareness of humans"],
        "potential_challenges": ["fragile objects", "heavy items", "tight spaces"]
    }}
    """
```

### Social Interaction Planning

```python
def social_interaction_prompt(user_request, user_context):
    return f"""
    The robot needs to interact socially with a human based on this request: "{user_request}"
    User Context: {user_context}

    The robot should:
    1. Understand the social context and appropriate response
    2. Plan a response that is helpful and socially appropriate
    3. Consider the user's emotional state and needs
    4. Execute the interaction safely

    Generate a social interaction plan that includes:
    - Appropriate greeting/response
    - Any physical actions needed
    - Safety considerations for human interaction
    - Social norms compliance

    Response format:
    {{
        "interaction_plan": {{
            "greeting": "Appropriate greeting based on context",
            "main_action": "Primary action to fulfill request",
            "follow_up": "Potential follow-up actions",
            "verbal_response": "What the robot should say"
        }},
        "physical_actions": [
            {{"step": 1, "action": "orient_towards_user", "description": "Turn to face user"}},
            {{"step": 2, "action": "maintain_appropriate_distance", "description": "Stay at socially appropriate distance"}},
            {{"step": 3, "action": "perform_requested_action", "description": "Execute the main request"}},
            {{"step": 4, "action": "await_feedback", "description": "Wait for user response"}}
        ],
        "verbal_script": [
            "Hello! I understand you'd like me to {user_request}",
            "I'll help you with that right away",
            "Is there anything specific you'd like me to know about how to do this?"
        ],
        "safety_considerations": ["maintain safe distance", "awareness of personal space", "respectful interaction"],
        "social_norms": ["politeness", "respect for personal boundaries", "appropriate response tone"]
    }}
    """
```

## Context-Aware Planning Prompts

### Time and Environment Aware Planning

```python
def context_aware_planning_prompt(task, current_time, environment_state, user_preferences):
    return f"""
    Plan the following task with full context awareness:
    Task: {task}
    Current Time: {current_time}
    Environment State: {environment_state}
    User Preferences: {user_preferences}

    Consider time-sensitive factors:
    - Time of day (affects lighting, human activity, etc.)
    - Day of week (affects routines, availability)
    - Seasonal factors (if relevant)
    - Current environment state (occupied spaces, lighting, noise)
    - User preferences and routines

    Generate a context-aware plan that optimizes for:
    1. Time-appropriate behavior
    2. Environment-aware execution
    3. User preference compliance
    4. Safety and efficiency

    Response format:
    {{
        "context_analysis": {{
            "time_factors": "How time affects the task",
            "environment_factors": "How current environment affects the task",
            "user_preference_alignment": "How plan aligns with user preferences"
        }},
        "optimized_plan": [
            {{"step": 1, "action": "assess_context", "description": "Evaluate time, environment, and preferences"}},
            {{"step": 2, "action": "adapt_behavior", "description": "Adjust behavior based on context"}},
            {{"step": 3, "action": "execute_task", "description": "Perform the main task"}},
            {{"step": 4, "action": "verify_compliance", "description": "Ensure compliance with context factors"}}
        ],
        "adaptations_made": ["list of context-specific adaptations"],
        "estimated_time": "Adjusted time based on context",
        "context_sensitive_considerations": ["time", "environment", "user preferences"]
    }}
    """
```

## Safety-Conscious Planning Prompts

### Safety-First Task Execution

```python
def safety_conscious_planning_prompt(task, safety_constraints):
    return f"""
    Plan the following task with safety as the highest priority:
    Task: {task}
    Safety Constraints: {safety_constraints}

    The plan must:
    1. Prioritize human safety above task completion
    2. Consider robot safety and longevity
    3. Account for environmental safety
    4. Include emergency procedures
    5. Verify safety at each step

    Generate a safety-conscious plan with multiple safety checks and fallback procedures.

    Response format:
    {{
        "safety_first_plan": [
            {{"step": 1, "action": "safety_assessment", "description": "Assess all safety factors before proceeding"}},
            {{"step": 2, "action": "risk_analysis", "description": "Identify potential risks"}},
            {{"step": 3, "action": "safety_preparation", "description": "Prepare safety measures"}},
            {{"step": 4, "action": "execute_with_monitoring", "description": "Execute task with continuous safety monitoring"}},
            {{"step": 5, "action": "post_execution_check", "description": "Verify no safety issues after task"}}
        ],
        "safety_checks": [
            "human_presence_detection",
            "obstacle_verification",
            "safe_speed_maintenance",
            "emergency_stop_readiness"
        ],
        "emergency_procedures": [
            "immediate_stop",
            "safe_position_return",
            "human_alert",
            "system_shutdown_if_critical"
        ],
        "risk_mitigation": ["list of specific risk mitigations"],
        "safety_priority_score": "High/Medium/Low safety priority"
    }}
    """
```

## Learning-Adaptive Planning Prompts

### Plan Adaptation Based on Experience

```python
def adaptive_planning_prompt(task, previous_attempts, current_context):
    return f"""
    Generate an adaptive plan for: {task}
    Previous Attempts: {previous_attempts}
    Current Context: {current_context}

    The robot has attempted similar tasks before. Use past experience to improve the plan:
    - What worked well in previous attempts
    - What failed and why
    - How current context differs from previous attempts
    - Adaptations to improve success rate

    Create a plan that learns from experience and adapts to current conditions.

    Response format:
    {{
        "learning_integration": {{
            "successful_elements": "Elements from past attempts that worked well",
            "failure_analysis": "Analysis of why previous attempts failed",
            "context_differences": "How current context differs from past attempts",
            "improvement_strategy": "How to improve based on learning"
        }},
        "adaptive_plan": [
            {{"step": 1, "action": "context_comparison", "description": "Compare current situation with past attempts"}},
            {{"step": 2, "action": "apply_lessons", "description": "Apply lessons learned from past attempts"}},
            {{"step": 3, "action": "adapt_approach", "description": "Modify approach based on context differences"}},
            {{"step": 4, "action": "execute_improved_plan", "description": "Execute the enhanced plan"}},
            {{"step": 5, "action": "evaluate_outcome", "description": "Assess success for future learning"}}
        ],
        "adaptations_made": ["specific adaptations based on learning"],
        "expected_improvement": "How this plan should perform better than previous attempts",
        "learning_opportunities": ["what to learn from this attempt"]
    }}
    """
```

## Multi-Modal Integration Prompts

### Vision-Language-Action Coordination

```python
def multimodal_coordination_prompt(task_description, visual_input, audio_input):
    return f"""
    Coordinate a plan using multiple modalities:
    Task: {task_description}
    Visual Input: {visual_input}
    Audio Input: {audio_input}

    Integrate information from all modalities to create a comprehensive plan:
    1. Interpret visual scene and identify relevant objects/actions
    2. Process audio input for commands, questions, or environmental sounds
    3. Synthesize information across modalities
    4. Generate coordinated action plan

    The plan should demonstrate understanding across vision, language, and action domains.

    Response format:
    {{
        "multimodal_analysis": {{
            "visual_analysis": "Analysis of visual input and relevant objects",
            "language_analysis": "Analysis of language commands/requests",
            "audio_context": "Relevant audio information (non-language)",
            "cross_modal_synthesis": "How modalities inform each other"
        }},
        "coordinated_plan": [
            {{"step": 1, "action": "integrate_inputs", "description": "Combine information from all modalities"}},
            {{"step": 2, "action": "ground_commands", "description": "Ground language commands in visual scene"}},
            {{"step": 3, "action": "plan_multimodal_response", "description": "Plan response using all modalities"}},
            {{"step": 4, "action": "execute_coordination", "description": "Execute plan with multimodal feedback"}},
            {{"step": 5, "action": "verify_integration", "description": "Confirm multimodal coordination success"}}
        ],
        "modality_dependencies": "How each modality contributes to the plan",
        "sensory_requirements": ["list of required sensory inputs"],
        "feedback_loops": ["how each modality provides feedback during execution"]
    }}
    """
```

## ROS 2 Integration Examples

### Planning for ROS 2 Action Execution

```python
def ros2_action_planning_prompt(task, ros2_capabilities):
    return f"""
    Generate a plan suitable for ROS 2 execution:
    Task: {task}
    Available ROS 2 Capabilities: {ros2_capabilities}

    The plan should be structured to work with ROS 2 action servers, services, and topics.
    Consider the asynchronous nature of ROS 2 and the need for feedback during execution.

    Response format (structured for ROS 2):
    {{
        "ros2_compatible_plan": [
            {{
                "step": 1,
                "ros2_action": "action_name",
                "parameters": {{"param1": "value1"}},
                "feedback_topic": "feedback_topic_name",
                "result_callback": "result_handler_function",
                "timeout": 30.0,
                "description": "What this step does"
            }},
            {{
                "step": 2,
                "ros2_service": "service_name",
                "request": {{"req_field": "value"}},
                "response_handler": "response_handler_function",
                "description": "What this step does"
            }}
        ],
        "ros2_topics_used": ["list of topics the plan will subscribe/publish to"],
        "action_servers_required": ["list of action servers needed"],
        "service_clients_used": ["list of services the plan will call"],
        "execution_monitoring": "How to monitor progress in ROS 2 context",
        "error_handling": "How to handle ROS 2 specific errors (timeouts, connection issues, etc.)"
    }}
    """
```

## Prompt Engineering Best Practices

### Template for General Task Planning

```python
def general_task_planning_template(task, context=None, constraints=None, preferences=None):
    """
    General template for creating effective planning prompts
    """
    context_section = f"Context: {context}" if context else "Context: Standard indoor environment"
    constraints_section = f"Constraints: {constraints}" if constraints else "Constraints: None specified"
    preferences_section = f"Preferences: {preferences}" if preferences else "Preferences: Standard operation"

    return f"""
    Task: {task}
    {context_section}
    {constraints_section}
    {preferences_section}

    Plan Requirements:
    1. Break down the task into logical, executable steps
    2. Consider safety at each step
    3. Account for the robot's capabilities and limitations
    4. Include error handling and fallback procedures
    5. Optimize for efficiency while ensuring quality

    Provide a detailed plan with:
    - Sequential steps with clear actions
    - Parameters for each action
    - Expected outcomes
    - Safety considerations
    - Potential challenges and mitigations

    Response format:
    {{
        "task_breakdown": [{{"step": number, "action": "action_name", "parameters": {{}}, "description": "what it does"}}],
        "estimated_duration": "time estimate",
        "required_capabilities": ["list of robot capabilities needed"],
        "safety_considerations": ["list of safety factors"],
        "success_criteria": ["how to verify task completion"],
        "failure_modes": ["potential ways the plan could fail"],
        "recovery_procedures": ["how to handle failures"]
    }}
    """
```

## Example Usage in Code

```python
class VLAPlanningPrompts:
    """
    Class to manage and use various planning prompts
    """
    @staticmethod
    def create_navigation_prompt(destination, current_location=None):
        context = f"Current location: {current_location}" if current_location else "Location unknown"
        return f"""
        Navigate from current position to {destination}.
        {context}
        Consider obstacles, optimal path, and safety.

        {{
            "plan": [
                {{"step": 1, "action": "localize", "description": "Determine current position"}},
                {{"step": 2, "action": "plan_path", "parameters": {{"destination": "{destination}"}}, "description": "Compute navigation path"}},
                {{"step": 3, "action": "navigate", "parameters": {{"path": "computed_path"}}, "description": "Execute navigation"}},
                {{"step": 4, "action": "verify_arrival", "parameters": {{"destination": "{destination}"}}, "description": "Confirm arrival"}}
            ],
            "safety_considerations": ["obstacle_avoidance", "safe_speed"],
            "estimated_time": "variable based on distance"
        }}
        """

    @staticmethod
    def create_object_interaction_prompt(object_name, action, location=None):
        location_clause = f" at {location}" if location else ""
        return f"""
        Robot should {action} the {object_name}{location_clause}.
        Detect the object, plan approach, execute action safely.

        {{
            "plan": [
                {{"step": 1, "action": "detect_object", "parameters": {{"object": "{object_name}"}}, "description": "Locate {object_name}"}},
                {{"step": 2, "action": "plan_approach", "parameters": {{"object": "{object_name}"}}, "description": "Plan safe approach to {object_name}"}},
                {{"step": 3, "action": "execute_action", "parameters": {{"object": "{object_name}", "action": "{action}"}}, "description": "{action.capitalize()} the {object_name}"}},
                {{"step": 4, "action": "verify_success", "parameters": {{"action": "{action}", "object": "{object_name}"}}, "description": "Confirm successful {action}"}}
            ],
            "safety_considerations": ["secure_grasp", "stable_manipulation"],
            "required_capabilities": ["object_detection", "manipulation"]
        }}
        """

# Example usage
if __name__ == "__main__":
    # Example: Create a prompt for a simple task
    prompt = VLAPlanningPrompts.create_navigation_prompt("kitchen")
    print("Navigation Prompt:")
    print(prompt)

    print("\n" + "="*50 + "\n")

    # Example: Create a prompt for object interaction
    prompt = VLAPlanningPrompts.create_object_interaction_prompt("red cup", "grasp", "table")
    print("Object Interaction Prompt:")
    print(prompt)
```

These planning prompts provide a foundation for generating effective action plans in VLA systems. They can be adapted and specialized based on specific robot capabilities, environments, and task requirements.