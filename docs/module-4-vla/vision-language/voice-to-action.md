---
sidebar_position: 2
---

# Voice-to-Action Pipeline

## Overview

The Voice-to-Action pipeline transforms natural language commands into executable robot actions. This pipeline is crucial for enabling intuitive human-robot interaction, allowing users to communicate with humanoid robots using everyday language rather than complex programming interfaces.

## Pipeline Architecture

### High-Level Architecture

```
Voice Input → Speech Recognition → Natural Language Understanding → Action Planning → Robot Execution
```

### Detailed Pipeline Components

#### 1. Audio Processing
The initial stage captures and processes audio input:

```python
import numpy as np
import scipy.signal as signal
from scipy.io import wavfile

class AudioProcessor:
    def __init__(self, sample_rate=16000, chunk_size=1024):
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.audio_buffer = []

    def preprocess_audio(self, audio_data):
        # Apply noise reduction
        denoised = self.apply_noise_reduction(audio_data)

        # Normalize audio
        normalized = self.normalize_audio(denoised)

        # Apply pre-emphasis filter
        emphasized = self.pre_emphasis_filter(normalized)

        return emphasized

    def apply_noise_reduction(self, audio_data):
        # Apply spectral subtraction for noise reduction
        # Implementation would use techniques like spectral subtraction
        return audio_data

    def normalize_audio(self, audio_data):
        # Normalize audio to range [-1, 1]
        return audio_data / np.max(np.abs(audio_data))

    def pre_emphasis_filter(self, audio_data, pre_emph_coeff=0.97):
        # Apply pre-emphasis to boost high frequencies
        return signal.lfilter([1, -pre_emph_coeff], [1], audio_data)
```

#### 2. Speech Recognition
Converts speech to text using automatic speech recognition (ASR):

```python
import speech_recognition as sr
import torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

class SpeechRecognizer:
    def __init__(self):
        # Using Hugging Face Wav2Vec2 model
        self.processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-large-960h")
        self.model = Wav2Vec2ForCTC.from_pretrained("facebook/wav2vec2-large-960h")

    def recognize_speech(self, audio_data):
        # Process audio
        inputs = self.processor(
            audio_data,
            sampling_rate=16000,
            return_tensors="pt",
            padding=True
        )

        # Perform inference
        with torch.no_grad():
            logits = self.model(inputs.input_values).logits

        # Decode to text
        predicted_ids = torch.argmax(logits, dim=-1)
        transcription = self.processor.batch_decode(predicted_ids)[0]

        return transcription

    def recognize_speech_with_confidence(self, audio_data):
        # Enhanced version with confidence scoring
        transcription = self.recognize_speech(audio_data)

        # Calculate confidence (simplified approach)
        confidence = self.calculate_confidence(transcription)

        return {
            'text': transcription,
            'confidence': confidence
        }

    def calculate_confidence(self, text):
        # Calculate confidence based on various factors
        # This is a simplified example
        return 0.95  # Placeholder
```

#### 3. Natural Language Understanding (NLU)
Interprets the meaning of the transcribed text:

```python
import spacy
from transformers import AutoTokenizer, AutoModelForTokenClassification
from transformers import pipeline

class NaturalLanguageUnderstanding:
    def __init__(self):
        # Load spaCy model for basic NLP
        self.nlp = spacy.load("en_core_web_sm")

        # Load model for named entity recognition
        self.ner_pipeline = pipeline(
            "ner",
            model="dbmdz/bert-large-cased-finetuned-conll03-english",
            aggregation_strategy="simple"
        )

    def parse_command(self, text):
        # Parse the command to extract intent and entities
        doc = self.nlp(text)

        # Extract intent (action to be performed)
        intent = self.extract_intent(doc)

        # Extract entities (objects, locations, etc.)
        entities = self.extract_entities(text)

        # Extract spatial relationships
        spatial_relations = self.extract_spatial_relations(doc)

        return {
            'intent': intent,
            'entities': entities,
            'spatial_relations': spatial_relations,
            'original_text': text
        }

    def extract_intent(self, doc):
        # Extract the main action/intent from the sentence
        verbs = [token.lemma_ for token in doc if token.pos_ == "VERB"]
        if verbs:
            return verbs[0]  # Use the first verb as the intent
        return "unknown"

    def extract_entities(self, text):
        # Use NER to extract named entities
        entities = self.ner_pipeline(text)

        # Group entities by type
        grouped_entities = {}
        for entity in entities:
            entity_type = entity['entity_group']
            if entity_type not in grouped_entities:
                grouped_entities[entity_type] = []
            grouped_entities[entity_type].append({
                'text': entity['word'],
                'start': entity['start'],
                'end': entity['end'],
                'confidence': entity['score']
            })

        return grouped_entities

    def extract_spatial_relations(self, doc):
        # Extract spatial relationships (near, on, under, etc.)
        spatial_relations = []

        for token in doc:
            if token.dep_ in ["prep", "pobj"] and token.head.pos_ == "VERB":
                if token.text in ["near", "on", "under", "above", "next to", "in front of", "behind"]:
                    spatial_relations.append({
                        'relation': token.text,
                        'governor': token.head.text,
                        'object': token.head.head.text if token.head.head else None
                    })

        return spatial_relations
```

## Voice Command Processing Framework

### Command Parser

```python
class VoiceCommandParser:
    def __init__(self):
        self.nlu = NaturalLanguageUnderstanding()
        self.action_mapper = ActionMapper()

    def process_voice_command(self, audio_data, speech_recognizer):
        # Step 1: Convert speech to text
        recognition_result = speech_recognizer.recognize_speech_with_confidence(audio_data)

        if recognition_result['confidence'] < 0.7:
            return {
                'status': 'error',
                'message': 'Low confidence in speech recognition',
                'confidence': recognition_result['confidence']
            }

        text = recognition_result['text']

        # Step 2: Parse the natural language command
        parsed_command = self.nlu.parse_command(text)

        # Step 3: Map to robot action
        robot_action = self.action_mapper.map_to_action(parsed_command)

        # Step 4: Validate the action
        validation_result = self.validate_action(robot_action)

        if not validation_result['valid']:
            return {
                'status': 'error',
                'message': validation_result['error'],
                'suggested_corrections': validation_result.get('suggestions', [])
            }

        return {
            'status': 'success',
            'action': robot_action,
            'confidence': recognition_result['confidence'],
            'parsed_command': parsed_command
        }

    def validate_action(self, action):
        # Validate that the action is executable by the robot
        if not action:
            return {
                'valid': False,
                'error': 'No action could be extracted from the command'
            }

        # Check if action is supported by the robot
        if not self.is_action_supported(action['type']):
            return {
                'valid': False,
                'error': f'Action type {action["type"]} not supported',
                'suggestions': self.get_similar_actions(action['type'])
            }

        # Check if required objects are available
        if 'target_object' in action and not self.is_object_available(action['target_object']):
            return {
                'valid': False,
                'error': f'Target object {action["target_object"]} not available',
                'suggestions': self.get_available_objects()
            }

        return {'valid': True}

    def is_action_supported(self, action_type):
        # Check if the robot supports this action type
        supported_actions = [
            'move_to', 'pick_up', 'place', 'grasp', 'release',
            'navigate', 'follow', 'greet', 'answer_question'
        ]
        return action_type in supported_actions

    def is_object_available(self, object_name):
        # Check if object is available in the current scene
        # This would interface with perception system
        return True  # Placeholder
```

## Action Mapping

### Intent-to-Action Mapping

```python
class ActionMapper:
    def __init__(self):
        self.intent_action_mapping = {
            # Movement commands
            'go': 'navigate',
            'move': 'navigate',
            'walk': 'navigate',
            'come': 'navigate',
            'follow': 'follow',

            # Manipulation commands
            'pick': 'pick_up',
            'grasp': 'pick_up',
            'take': 'pick_up',
            'grab': 'pick_up',
            'lift': 'pick_up',
            'place': 'place',
            'put': 'place',
            'release': 'release',
            'drop': 'release',

            # Interaction commands
            'greet': 'greet',
            'hello': 'greet',
            'hi': 'greet',
            'introduce': 'introduce',
            'introduction': 'introduce',

            # Navigation commands
            'stop': 'stop',
            'wait': 'wait',
            'halt': 'stop'
        }

        # Object type mappings
        self.object_synonyms = {
            'water': ['water', 'bottle of water', 'water bottle'],
            'coffee': ['coffee', 'cup of coffee', 'coffee cup'],
            'book': ['book', 'textbook', 'novel'],
            'cup': ['cup', 'mug', 'glass'],
            'phone': ['phone', 'mobile', 'cell phone'],
            'laptop': ['laptop', 'computer', 'notebook'],
            'chair': ['chair', 'seat'],
            'table': ['table', 'desk']
        }

    def map_to_action(self, parsed_command):
        intent = parsed_command['intent']
        entities = parsed_command['entities']

        # Map intent to action
        action_type = self.intent_action_mapping.get(intent, 'unknown')

        # Extract target object if available
        target_object = self.extract_target_object(entities)

        # Extract location if available
        location = self.extract_location(entities)

        # Build action object
        action = {
            'type': action_type,
            'confidence': parsed_command.get('confidence', 1.0),
            'parameters': {}
        }

        if target_object:
            action['parameters']['target_object'] = target_object

        if location:
            action['parameters']['location'] = location

        # Add spatial relationships
        if parsed_command.get('spatial_relations'):
            action['parameters']['spatial_relations'] = parsed_command['spatial_relations']

        return action

    def extract_target_object(self, entities):
        # Extract target object from named entities
        if 'MISC' in entities or 'OBJECT' in entities:
            # This would be more sophisticated in practice
            # looking for object-related entities
            pass

        # Look in tokens for object mentions
        # This is a simplified approach
        return entities.get('MISC', [{}])[0].get('text', None) if entities.get('MISC') else None

    def extract_location(self, entities):
        # Extract location from named entities (LOC, GPE, etc.)
        location_types = ['LOC', 'GPE', 'FAC']  # Location, GeoPolitical Entity, Facility
        for loc_type in location_types:
            if loc_type in entities and entities[loc_type]:
                return entities[loc_type][0]['text']
        return None
```

## Integration with ROS 2

### ROS 2 Action Client

```python
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from geometry_msgs.msg import Pose
from std_msgs.msg import String
from action_msgs.msg import GoalStatus

class VoiceActionExecutor(Node):
    def __init__(self):
        super().__init__('voice_action_executor')

        # Publishers
        self.command_publisher = self.create_publisher(String, '/voice_commands', 10)
        self.status_publisher = self.create_publisher(String, '/voice_status', 10)

        # Action clients for different robot capabilities
        self.nav_action_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.manipulation_action_client = ActionClient(self, ManipulationAction, 'manipulation')

        # Subscription to voice commands
        self.voice_subscriber = self.create_subscription(
            String,
            '/parsed_voice_commands',
            self.voice_command_callback,
            10
        )

    def voice_command_callback(self, msg):
        # Parse the voice command message
        command_data = self.parse_command_message(msg.data)

        # Execute the appropriate action
        self.execute_action(command_data)

    def parse_command_message(self, command_str):
        # Parse the command string into structured data
        # This would convert JSON string to dictionary
        import json
        try:
            return json.loads(command_str)
        except json.JSONDecodeError:
            return None

    def execute_action(self, command_data):
        action_type = command_data.get('type', 'unknown')

        if action_type == 'navigate':
            self.execute_navigation_action(command_data)
        elif action_type == 'pick_up':
            self.execute_manipulation_action(command_data)
        elif action_type == 'greet':
            self.execute_greeting_action(command_data)
        else:
            self.publish_status(f"Unknown action type: {action_type}")

    def execute_navigation_action(self, command_data):
        goal_msg = NavigateToPose.Goal()

        # Set target pose based on command parameters
        location = command_data.get('parameters', {}).get('location')
        if location:
            # Convert location name to coordinates (would use map lookup)
            goal_msg.pose = self.location_to_pose(location)
        else:
            # Use relative positioning or other methods
            goal_msg.pose = self.get_default_pose()

        # Send navigation goal
        self.nav_action_client.wait_for_server()
        future = self.nav_action_client.send_goal_async(goal_msg)
        future.add_done_callback(self.navigation_done_callback)

    def execute_manipulation_action(self, command_data):
        goal_msg = ManipulationAction.Goal()

        # Set manipulation parameters
        target_object = command_data.get('parameters', {}).get('target_object')
        if target_object:
            goal_msg.object_name = target_object
            goal_msg.action = "pick_up"  # or "place", "grasp", etc.

        # Send manipulation goal
        self.manipulation_action_client.wait_for_server()
        future = self.manipulation_action_client.send_goal_async(goal_msg)
        future.add_done_callback(self.manipulation_done_callback)

    def navigation_done_callback(self, future):
        goal_handle = future.result()
        if goal_handle.status == GoalStatus.STATUS_SUCCEEDED:
            self.publish_status("Navigation completed successfully")
        else:
            self.publish_status("Navigation failed")

    def manipulation_done_callback(self, future):
        goal_handle = future.result()
        if goal_handle.status == GoalStatus.STATUS_SUCCEEDED:
            self.publish_status("Manipulation completed successfully")
        else:
            self.publish_status("Manipulation failed")

    def publish_status(self, status_msg):
        status = String()
        status.data = status_msg
        self.status_publisher.publish(status)
```

## Advanced Voice Processing

### Context-Aware Processing

```python
class ContextAwareVoiceProcessor:
    def __init__(self):
        self.context_history = []
        self.current_scene_objects = []
        self.robot_state = {}
        self.user_preferences = {}

    def process_command_with_context(self, command, current_context=None):
        # Update context with current information
        if current_context:
            self.update_context(current_context)

        # Parse the command considering context
        parsed_command = self.parse_command_in_context(command)

        # Resolve ambiguous references using context
        resolved_command = self.resolve_ambiguities(parsed_command)

        return resolved_command

    def update_context(self, context):
        # Update the current context
        self.context_history.append(context)

        # Keep only recent context (last 10 interactions)
        if len(self.context_history) > 10:
            self.context_history = self.context_history[-10:]

        # Update current scene objects
        self.current_scene_objects = context.get('scene_objects', [])

        # Update robot state
        self.robot_state = context.get('robot_state', {})

    def parse_command_in_context(self, command):
        # Parse command with awareness of current context
        # This would use the context to disambiguate references
        base_parsed = self.base_parser.parse(command)

        # Resolve pronouns based on context
        base_parsed = self.resolve_pronouns(base_parsed)

        # Resolve spatial references based on robot position
        base_parsed = self.resolve_spatial_references(base_parsed)

        return base_parsed

    def resolve_pronouns(self, parsed_command):
        # Resolve pronouns like "it", "that", "there" based on context
        if 'it' in parsed_command['original_text'].lower():
            # Find the most recently mentioned object
            recent_objects = self.get_recently_mentioned_objects()
            if recent_objects:
                # Replace "it" with the most likely object
                parsed_command['resolved_entities'] = {
                    'pronoun_resolution': {
                        'it': recent_objects[0]
                    }
                }

        return parsed_command

    def resolve_spatial_references(self, parsed_command):
        # Resolve spatial references like "over there", "this way"
        robot_pos = self.robot_state.get('position', {'x': 0, 'y': 0})

        # This would map relative spatial terms to specific locations
        # based on robot's current position and orientation
        return parsed_command

    def get_recently_mentioned_objects(self):
        # Get objects mentioned in recent context
        recent_objects = []
        for context in reversed(self.context_history[-5:]):  # Look at last 5 contexts
            if 'scene_objects' in context:
                recent_objects.extend(context['scene_objects'])

        # Remove duplicates while preserving order
        seen = set()
        unique_objects = []
        for obj in recent_objects:
            if obj not in seen:
                seen.add(obj)
                unique_objects.append(obj)

        return unique_objects
```

## Error Handling and Recovery

### Command Clarification System

```python
class CommandClarificationSystem:
    def __init__(self):
        self.ambiguity_patterns = [
            # Patterns that indicate ambiguity
            r'\b(there|that|it|this|those|these)\b',
            r'\b(over there|right there|around here)\b',
            r'\b(the one|that one)\b'
        ]

    def detect_ambiguity(self, parsed_command):
        # Check if the command contains ambiguous references
        original_text = parsed_command.get('original_text', '').lower()

        for pattern in self.ambiguity_patterns:
            import re
            if re.search(pattern, original_text):
                return True

        # Check for multiple possible interpretations
        entities = parsed_command.get('entities', {})
        if len(entities.get('MISC', [])) > 1:
            # Multiple objects mentioned - might be ambiguous
            return True

        return False

    def generate_clarification_request(self, ambiguous_command):
        # Generate a request for clarification
        entities = ambiguous_command.get('entities', {})

        if self.has_multiple_objects(entities):
            return self.request_object_disambiguation(entities)
        elif self.has_ambiguous_pronouns(ambiguous_command):
            return self.request_pronoun_resolution(ambiguous_command)
        else:
            return self.request_general_clarification(ambiguous_command)

    def request_object_disambiguation(self, entities):
        # Request user to specify which object they mean
        object_list = [ent['text'] for ent in entities.get('MISC', [])]
        return f"I found multiple objects: {', '.join(object_list)}. Which one do you mean?"

    def request_pronoun_resolution(self, command):
        # Request clarification for pronouns
        return "Could you please specify what you're referring to?"

    def request_general_clarification(self, command):
        # General clarification request
        return "I'm not sure I understood. Could you please rephrase that?"

    def has_multiple_objects(self, entities):
        # Check if multiple objects are mentioned
        return len(entities.get('MISC', [])) > 1

    def has_ambiguous_pronouns(self, command):
        # Check for ambiguous pronouns
        text = command.get('original_text', '').lower()
        pronouns = ['it', 'that', 'this', 'there']
        return any(pronoun in text for pronoun in pronouns)
```

## Performance Optimization

### Efficient Processing Pipeline

```python
import asyncio
import concurrent.futures
from queue import Queue

class EfficientVoicePipeline:
    def __init__(self, num_workers=4):
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=num_workers)
        self.speech_recognizer = SpeechRecognizer()
        self.nlu_processor = NaturalLanguageUnderstanding()
        self.action_mapper = ActionMapper()

        # Queues for different processing stages
        self.audio_queue = Queue()
        self.text_queue = Queue()
        self.parsed_queue = Queue()

    async def process_audio_stream(self, audio_stream):
        # Process audio stream in real-time
        tasks = []

        for audio_chunk in audio_stream:
            # Submit audio processing task
            task = self.executor.submit(
                self.speech_recognizer.recognize_speech_with_confidence,
                audio_chunk
            )
            tasks.append(task)

        # Wait for all tasks to complete
        results = [task.result() for task in tasks]

        # Process results
        for result in results:
            if result['confidence'] > 0.7:
                parsed = await self.process_text_async(result['text'])
                yield parsed

    async def process_text_async(self, text):
        # Process text asynchronously
        loop = asyncio.get_event_loop()

        # Parse command
        parsed_command = await loop.run_in_executor(
            self.executor,
            self.nlu_processor.parse_command,
            text
        )

        # Map to action
        action = await loop.run_in_executor(
            self.executor,
            self.action_mapper.map_to_action,
            parsed_command
        )

        return {
            'text': text,
            'parsed': parsed_command,
            'action': action
        }
```

## Integration with Isaac Sim

### Simulation-Based Training

```python
class SimulatedVoiceTraining:
    def __init__(self, isaac_sim_env):
        self.sim_env = isaac_sim_env
        self.vla_pipeline = VoiceCommandParser()

    def generate_training_data(self, num_samples=1000):
        training_data = []

        for i in range(num_samples):
            # Generate random scene in Isaac Sim
            scene = self.sim_env.generate_random_scene()

            # Generate natural language command for the scene
            command = self.generate_command_for_scene(scene)

            # Generate ground truth action
            ground_truth_action = self.get_ground_truth_action(scene, command)

            # Add noise to simulate real audio
            noisy_audio = self.add_audio_noise(command)

            training_data.append({
                'scene': scene,
                'command': command,
                'audio': noisy_audio,
                'ground_truth_action': ground_truth_action
            })

        return training_data

    def generate_command_for_scene(self, scene):
        # Generate natural language command based on scene
        # This would generate commands like "Pick up the red cup on the table"
        objects = scene.get_objects()
        if objects:
            target = objects[0]  # Simplified
            return f"Pick up the {target.color} {target.type}"
        return "Do nothing"

    def get_ground_truth_action(self, scene, command):
        # Get the correct action for the given scene and command
        # This would use the simulation state to determine correct action
        return {'type': 'pick_up', 'target': 'object_0'}
```

## Next Steps

After implementing the voice-to-action pipeline, proceed to:
- [LLM-based Cognitive Planning](../action-planning/llm-planning.md)
- [Multi-Modal Interaction](../action-planning/multi-modal.md)
- [Capstone Architecture](../capstone/architecture.md)

## Cross-References

- [ROS 2 Concepts](../../module-1-ros2/concepts/nodes-topics-services.md) - Understanding ROS 2 communication for voice systems
- [Perception Integration](../../module-3-ai-brain/perception/pipelines.md) - Combining voice with visual perception
- [Navigation Systems](../../module-3-ai-brain/navigation/nav2-setup.md) - Voice-controlled navigation
- [Digital Twin Integration](../../module-2-digital-twin/integration/ros-gazebo.md) - Simulation for voice system testing
- [VLA Foundations](./foundations.md) - Core concepts for voice-language integration
- [LLM Planning](../action-planning/llm-planning.md) - Cognitive planning for voice commands