---
sidebar_position: 3
---

# Synthetic Dataset Export Examples

## Overview

This document provides practical examples of how to export synthetic datasets generated in Isaac Sim for use in training perception models. These examples cover various data formats and export workflows that are commonly used in robotics and computer vision applications.

## Dataset Export Pipeline

### Basic Export Script

```python
# export_synthetic_dataset.py
import omni
from omni.isaac.core import World
from omni.replicator.core import run
import omni.replicator.isaac as rep
import numpy as np
import json
import os
from PIL import Image
import cv2

class SyntheticDatasetExporter:
    def __init__(self, output_dir="synthetic_dataset", dataset_name="humanoid_perception"):
        self.output_dir = output_dir
        self.dataset_name = dataset_name
        self.annotations = []

        # Create output directories
        self._create_directories()

    def _create_directories(self):
        """Create necessary directories for dataset export"""
        dirs = [
            f"{self.output_dir}/images",
            f"{self.output_dir}/labels",
            f"{self.output_dir}/depth",
            f"{self.output_dir}/segmentation",
            f"{self.output_dir}/calibration"
        ]

        for dir_path in dirs:
            os.makedirs(dir_path, exist_ok=True)

    def setup_replicator(self):
        """Setup Isaac Sim replicator for synthetic data generation"""
        # Define the camera
        camera = rep.create.camera(
            position=(-1, -1, 1),
            look_at=(0, 0, 0)
        )

        # Define random objects for the scene
        def random_objects():
            with rep.randomizer:
                # Randomize object positions, materials, lighting
                pass

        # Register randomizer
        rep.randomizer.register(random_objects)

        # Setup annotators
        rgb_annotator = rep.AnnotatorRegistry.get_annotator("rgb")
        depth_annotator = rep.AnnotatorRegistry.get_annotator("distance_to_camera")
        seg_annotator = rep.AnnotatorRegistry.get_annotator("semantic_segmentation")

        # Attach annotators to camera
        rgb_annotator.attach([camera])
        depth_annotator.attach([camera])
        seg_annotator.attach([camera])

        return camera, rgb_annotator, depth_annotator, seg_annotator

    def export_frame_data(self, frame_id, rgb_data, depth_data, seg_data, annotations):
        """Export a single frame with all associated data"""
        # Save RGB image
        rgb_image = Image.fromarray(rgb_data)
        rgb_image.save(f"{self.output_dir}/images/frame_{frame_id:06d}.png")

        # Save depth data
        depth_image = Image.fromarray((depth_data * 255).astype(np.uint8))
        depth_image.save(f"{self.output_dir}/depth/frame_{frame_id:06d}_depth.png")

        # Save segmentation
        seg_image = Image.fromarray(seg_data.astype(np.uint8))
        seg_image.save(f"{self.output_dir}/segmentation/frame_{frame_id:06d}_seg.png")

        # Save annotations
        annotation_data = {
            "frame_id": frame_id,
            "image_path": f"images/frame_{frame_id:06d}.png",
            "depth_path": f"depth/frame_{frame_id:06d}_depth.png",
            "seg_path": f"segmentation/frame_{frame_id:06d}_seg.png",
            "annotations": annotations,
            "camera_intrinsics": self.get_camera_intrinsics(),
            "camera_extrinsics": self.get_camera_extrinsics()
        }

        with open(f"{self.output_dir}/labels/frame_{frame_id:06d}.json", "w") as f:
            json.dump(annotation_data, f, indent=2)

        self.annotations.append(annotation_data)

    def get_camera_intrinsics(self):
        """Get camera intrinsic parameters"""
        # Example intrinsic parameters
        return {
            "fx": 616.1787109375,  # Focal length x
            "fy": 616.1787109375,  # Focal length y
            "cx": 320.0,           # Principal point x
            "cy": 240.0,           # Principal point y
            "width": 640,
            "height": 480,
            "distortion": [0.0, 0.0, 0.0, 0.0, 0.0]  # [k1, k2, p1, p2, k3]
        }

    def get_camera_extrinsics(self):
        """Get camera extrinsic parameters"""
        # Example extrinsic parameters (4x4 transformation matrix)
        return [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 1.5],  # 1.5m height for humanoid camera
            [0.0, 0.0, 0.0, 1.0]
        ]

    def export_dataset_metadata(self):
        """Export dataset metadata"""
        metadata = {
            "dataset_name": self.dataset_name,
            "total_frames": len(self.annotations),
            "classes": self.get_class_mapping(),
            "export_date": "2025-01-01",
            "version": "1.0",
            "description": "Synthetic dataset for humanoid robot perception",
            "license": "CC BY 4.0",
            "image_size": [640, 480],
            "data_types": ["rgb", "depth", "segmentation", "annotations"]
        }

        with open(f"{self.output_dir}/dataset_info.json", "w") as f:
            json.dump(metadata, f, indent=2)

    def get_class_mapping(self):
        """Define class mapping for semantic segmentation"""
        return {
            "0": "background",
            "1": "humanoid_robot",
            "2": "human",
            "3": "table",
            "4": "chair",
            "5": "wall",
            "6": "floor",
            "7": "obstacle"
        }

# Example usage
def main():
    exporter = SyntheticDatasetExporter(
        output_dir="./synthetic_humanoid_dataset",
        dataset_name="humanoid_perception_v1"
    )

    # Setup replicator
    camera, rgb_annotator, depth_annotator, seg_annotator = exporter.setup_replicator()

    # Generate and export frames
    for frame_id in range(1000):  # Generate 1000 frames
        # Run simulation step
        # omni.usd.get_context().update_stage()

        # Get data from annotators
        rgb_data = rgb_annotator.get_data()
        depth_data = depth_annotator.get_data()
        seg_data = seg_annotator.get_data()

        # Generate dummy annotations (in real scenario, get from annotators)
        annotations = {
            "objects": [
                {
                    "class": "humanoid_robot",
                    "bbox": [100, 100, 200, 300],  # [x, y, width, height]
                    "pose": {"position": [0, 0, 0], "rotation": [0, 0, 0, 1]},
                    "occlusion": 0.0
                }
            ]
        }

        # Export frame data
        exporter.export_frame_data(frame_id, rgb_data, depth_data, seg_data, annotations)

        print(f"Exported frame {frame_id + 1}/1000")

    # Export dataset metadata
    exporter.export_dataset_metadata()
    print(f"Dataset exported to {exporter.output_dir}")

if __name__ == "__main__":
    main()
```

## COCO Format Export

### COCO Dataset Structure

```python
# coco_exporter.py
import json
import os
from PIL import Image
import numpy as np
from typing import List, Dict, Any

class COCOExporter:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        self.dataset = {
            "info": {
                "description": "Synthetic Humanoid Perception Dataset",
                "url": "http://example.com",
                "version": "1.0",
                "year": 2025,
                "contributor": "Isaac Sim",
                "date_created": "2025/01/01"
            },
            "licenses": [
                {
                    "id": 1,
                    "url": "http://creativecommons.org/licenses/by/4.0/",
                    "name": "Creative Commons Attribution 4.0 License"
                }
            ],
            "images": [],
            "annotations": [],
            "categories": []
        }
        self.annotation_id = 1
        self.image_id = 1

    def add_categories(self, categories: List[Dict[str, Any]]):
        """Add categories to the dataset"""
        for cat in categories:
            self.dataset["categories"].append({
                "id": cat["id"],
                "name": cat["name"],
                "supercategory": cat.get("supercategory", "object")
            })

    def add_image(self, image_path: str, width: int, height: int, file_name: str):
        """Add an image to the dataset"""
        image_info = {
            "id": self.image_id,
            "width": width,
            "height": height,
            "file_name": file_name,
            "license": 1,
            "flickr_url": "",
            "coco_url": "",
            "date_captured": "2025/01/01"
        }
        self.dataset["images"].append(image_info)

        # Copy image to output directory
        os.makedirs(os.path.join(self.output_dir, "images"), exist_ok=True)
        import shutil
        shutil.copy(image_path, os.path.join(self.output_dir, "images", file_name))

        return self.image_id

    def add_annotation(self, image_id: int, category_id: int, bbox: List[float],
                      segmentation: List[List[float]], area: float):
        """Add an annotation to the dataset"""
        annotation_info = {
            "id": self.annotation_id,
            "image_id": image_id,
            "category_id": category_id,
            "bbox": bbox,  # [x, y, width, height]
            "area": area,
            "segmentation": segmentation,
            "iscrowd": 0
        }
        self.dataset["annotations"].append(annotation_info)

        self.annotation_id += 1
        return self.annotation_id - 1

    def export(self):
        """Export the COCO dataset"""
        os.makedirs(self.output_dir, exist_ok=True)

        # Write the dataset to a JSON file
        output_path = os.path.join(self.output_dir, "annotations.json")
        with open(output_path, "w") as f:
            json.dump(self.dataset, f, indent=2)

        print(f"COCO dataset exported to {output_path}")

# Example usage for humanoid dataset
def export_humanoid_coco_dataset():
    exporter = COCOExporter("./coco_humanoid_dataset")

    # Define categories for humanoid perception
    categories = [
        {"id": 1, "name": "humanoid_robot", "supercategory": "robot"},
        {"id": 2, "name": "human", "supercategory": "person"},
        {"id": 3, "name": "table", "supercategory": "furniture"},
        {"id": 4, "name": "chair", "supercategory": "furniture"},
        {"id": 5, "name": "obstacle", "supercategory": "object"}
    ]

    exporter.add_categories(categories)

    # Example: Add images and annotations
    # In a real scenario, this would come from Isaac Sim
    for i in range(100):  # 100 sample images
        image_id = exporter.add_image(
            image_path=f"dummy_image_{i}.png",
            width=640,
            height=480,
            file_name=f"frame_{i:06d}.jpg"
        )

        # Add some dummy annotations
        exporter.add_annotation(
            image_id=image_id,
            category_id=1,  # humanoid_robot
            bbox=[100, 100, 200, 300],  # [x, y, width, height]
            segmentation=[[100, 100, 300, 100, 300, 400, 100, 400]],  # polygon
            area=200 * 300  # width * height
        )

    exporter.export()
```

## KITTI Format Export

### KITTI Dataset Structure

```python
# kitti_exporter.py
import os
import numpy as np
from typing import List, Dict, Tuple

class KITTIExporter:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        self._create_directories()

    def _create_directories(self):
        """Create KITTI-style directories"""
        dirs = [
            os.path.join(self.output_dir, "image_2"),  # Color images
            os.path.join(self.output_dir, "label_2"),  # Labels
            os.path.join(self.output_dir, "calib"),    # Calibration
            os.path.join(self.output_dir, "velodyne")  # Point clouds (if available)
        ]

        for dir_path in dirs:
            os.makedirs(dir_path, exist_ok=True)

    def export_calibration(self, frame_id: str, P_rect_00: np.ndarray,
                          R_rect_00: np.ndarray, Tr_velo_to_cam: np.ndarray):
        """Export calibration data in KITTI format"""
        calib_data = f"""P0: {' '.join(map(str, P_rect_00.flatten()))}
P1: {' '.join(map(str, P_rect_00.flatten()))}
P2: {' '.join(map(str, P_rect_00.flatten()))}
P3: {' '.join(map(str, P_rect_00.flatten()))}
R0_rect: {' '.join(map(str, R_rect_00.flatten()))}
Tr_velo_to_cam: {' '.join(map(str, Tr_velo_to_cam.flatten()))}
Tr_imu_to_velo: {' '.join(['0'] * 12)}
"""

        calib_path = os.path.join(self.output_dir, "calib", f"{frame_id}.txt")
        with open(calib_path, "w") as f:
            f.write(calib_data)

    def export_labels(self, frame_id: str, objects: List[Dict]):
        """Export object labels in KITTI format"""
        label_lines = []

        for obj in objects:
            # KITTI format: type, truncation, occlusion, alpha, bbox, dimensions, location, rotation_y, score
            label_line = (
                f"{obj['type']} "
                f"{obj['truncated']} "
                f"{obj['occluded']} "
                f"{obj['alpha']} "
                f"{obj['bbox_left']} {obj['bbox_top']} {obj['bbox_right']} {obj['bbox_bottom']} "
                f"{obj['dimensions_h']} {obj['dimensions_w']} {obj['dimensions_l']} "
                f"{obj['location_x']} {obj['location_y']} {obj['location_z']} "
                f"{obj['rotation_y']} "
                f"{obj.get('score', -1.0)}"
            )
            label_lines.append(label_line)

        label_path = os.path.join(self.output_dir, "label_2", f"{frame_id}.txt")
        with open(label_path, "w") as f:
            f.write("\n".join(label_lines))

    def export_frame(self, frame_id: str, image_path: str, objects: List[Dict],
                     calibration_data: Dict):
        """Export a complete frame with image, labels, and calibration"""
        # Copy image
        import shutil
        output_image_path = os.path.join(self.output_dir, "image_2", f"{frame_id}.png")
        shutil.copy(image_path, output_image_path)

        # Export labels
        self.export_labels(frame_id, objects)

        # Export calibration
        self.export_calibration(
            frame_id,
            calibration_data['P_rect_00'],
            calibration_data['R_rect_00'],
            calibration_data['Tr_velo_to_cam']
        )

# Example usage for humanoid KITTI dataset
def export_humanoid_kitti_dataset():
    exporter = KITTIExporter("./kitti_humanoid_dataset")

    # Sample calibration data
    P_rect_00 = np.array([
        [718.856, 0.0, 607.1928, 0.0],
        [0.0, 718.856, 185.2157, 0.0],
        [0.0, 0.0, 1.0, 0.0]
    ])

    R_rect_00 = np.eye(3)
    Tr_velo_to_cam = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0]
    ])

    calibration_data = {
        'P_rect_00': P_rect_00,
        'R_rect_00': R_rect_00,
        'Tr_velo_to_cam': Tr_velo_to_cam
    }

    # Sample objects for humanoid scene
    objects = [
        {
            'type': 'HUMANOID',
            'truncated': 0.0,
            'occluded': 0,
            'alpha': -1.48,
            'bbox_left': 712.4,
            'bbox_top': 143.0,
            'bbox_right': 810.73,
            'bbox_bottom': 307.92,
            'dimensions_h': 1.65,  # height
            'dimensions_w': 0.54,  # width
            'dimensions_l': 0.80,  # length
            'location_x': 2.88,
            'location_y': 1.84,
            'location_z': -1.05,
            'rotation_y': 2.21
        }
    ]

    # Export sample frames
    for i in range(50):  # 50 sample frames
        frame_id = f"{i:06d}"
        # In real scenario, image_path would come from Isaac Sim
        dummy_image_path = f"dummy_image_{i}.png"
        exporter.export_frame(frame_id, dummy_image_path, objects, calibration_data)

    print(f"KITTI dataset exported to {exporter.output_dir}")
```

## Custom Format Export

### Flexible Exporter for Multiple Formats

```python
# flexible_exporter.py
import os
import json
import yaml
import numpy as np
from PIL import Image
from typing import Dict, List, Any, Optional

class FlexibleDatasetExporter:
    def __init__(self, output_dir: str, format_type: str = "custom"):
        self.output_dir = output_dir
        self.format_type = format_type
        self.samples = []

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

    def export_sample(self, sample_data: Dict[str, Any], sample_id: str):
        """Export a single sample in the specified format"""
        if self.format_type == "custom":
            self._export_custom(sample_data, sample_id)
        elif self.format_type == "yaml":
            self._export_yaml(sample_data, sample_id)
        elif self.format_type == "json":
            self._export_json(sample_data, sample_id)
        else:
            raise ValueError(f"Unsupported format: {self.format_type}")

        self.samples.append(sample_id)

    def _export_custom(self, sample_data: Dict[str, Any], sample_id: str):
        """Export in a custom format suitable for Isaac ROS"""
        # Create sample directory
        sample_dir = os.path.join(self.output_dir, sample_id)
        os.makedirs(sample_dir, exist_ok=True)

        # Save image
        if 'image' in sample_data:
            image = Image.fromarray(sample_data['image'])
            image.save(os.path.join(sample_dir, "image.png"))

        # Save depth
        if 'depth' in sample_data:
            depth = Image.fromarray((sample_data['depth'] * 255).astype(np.uint8))
            depth.save(os.path.join(sample_dir, "depth.png"))

        # Save segmentation
        if 'segmentation' in sample_data:
            seg = Image.fromarray(sample_data['segmentation'].astype(np.uint8))
            seg.save(os.path.join(sample_dir, "segmentation.png"))

        # Save annotations
        if 'annotations' in sample_data:
            with open(os.path.join(sample_dir, "annotations.json"), "w") as f:
                json.dump(sample_data['annotations'], f, indent=2)

        # Save metadata
        metadata = {
            "sample_id": sample_id,
            "timestamp": sample_data.get("timestamp", "unknown"),
            "camera_params": sample_data.get("camera_params", {}),
            "lighting_conditions": sample_data.get("lighting_conditions", {}),
            "scene_description": sample_data.get("scene_description", "")
        }

        with open(os.path.join(sample_dir, "metadata.json"), "w") as f:
            json.dump(metadata, f, indent=2)

    def _export_yaml(self, sample_data: Dict[str, Any], sample_id: str):
        """Export in YAML format"""
        yaml_data = {
            "sample_id": sample_id,
            "data": sample_data
        }

        yaml_path = os.path.join(self.output_dir, f"{sample_id}.yaml")
        with open(yaml_path, "w") as f:
            yaml.dump(yaml_data, f, default_flow_style=False)

    def _export_json(self, sample_data: Dict[str, Any], sample_id: str):
        """Export in JSON format"""
        json_data = {
            "sample_id": sample_id,
            "data": sample_data
        }

        json_path = os.path.join(self.output_dir, f"{sample_id}.json")
        with open(json_path, "w") as f:
            json.dump(json_data, f, indent=2)

    def export_dataset_manifest(self):
        """Export a manifest file for the entire dataset"""
        manifest = {
            "dataset_name": f"{self.format_type}_synthetic_dataset",
            "format": self.format_type,
            "total_samples": len(self.samples),
            "sample_ids": self.samples,
            "export_date": "2025-01-01",
            "description": f"Synthetic dataset in {self.format_type} format for humanoid perception"
        }

        manifest_path = os.path.join(self.output_dir, "manifest.json")
        with open(manifest_path, "w") as f:
            json.dump(manifest, f, indent=2)

        return manifest_path

# Example usage for Isaac ROS synthetic dataset
def export_isaac_ros_synthetic_dataset():
    # Example 1: Custom format for Isaac ROS
    custom_exporter = FlexibleDatasetExporter(
        "./isaac_ros_custom_dataset",
        format_type="custom"
    )

    # Generate sample data (in real scenario, this comes from Isaac Sim)
    for i in range(10):
        sample_id = f"sample_{i:04d}"

        # Create dummy sample data
        sample_data = {
            "image": np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8),
            "depth": np.random.random((480, 640)).astype(np.float32),
            "segmentation": np.random.randint(0, 8, (480, 640), dtype=np.uint8),
            "annotations": {
                "objects": [
                    {
                        "class": "humanoid_robot",
                        "bbox": [100, 100, 200, 300],
                        "confidence": 0.95,
                        "pose": {"x": 1.0, "y": 2.0, "z": 0.0}
                    }
                ]
            },
            "timestamp": f"2025-01-01T12:00:{i:02d}",
            "camera_params": {
                "fx": 616.1787109375,
                "fy": 616.1787109375,
                "cx": 320.0,
                "cy": 240.0
            },
            "lighting_conditions": {
                "intensity": 1.0,
                "color_temperature": 6500
            },
            "scene_description": "Indoor humanoid robot scene with obstacles"
        }

        custom_exporter.export_sample(sample_data, sample_id)

    custom_exporter.export_dataset_manifest()
    print(f"Custom dataset exported to {custom_exporter.output_dir}")

    # Example 2: JSON format
    json_exporter = FlexibleDatasetExporter(
        "./isaac_ros_json_dataset",
        format_type="json"
    )

    # Export same data in JSON format
    for i in range(5):
        sample_id = f"json_sample_{i:04d}"
        sample_data = {"example": f"data_{i}", "value": i * 10}
        json_exporter.export_sample(sample_data, sample_id)

    json_exporter.export_dataset_manifest()
    print(f"JSON dataset exported to {json_exporter.output_dir}")
```

## Isaac ROS Integration

### Dataset Loading Node

```python
# dataset_loader.py
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from vision_msgs.msg import Detection2DArray
from std_msgs.msg import Header
from cv_bridge import CvBridge
import numpy as np
import json
import os
from PIL import Image as PILImage

class SyntheticDatasetLoader(Node):
    def __init__(self):
        super().__init__('synthetic_dataset_loader')

        # Parameters
        self.dataset_path = self.declare_parameter(
            'dataset_path',
            './synthetic_humanoid_dataset'
        ).get_parameter_value().string_value

        self.publish_rate = self.declare_parameter(
            'publish_rate',
            10
        ).get_parameter_value().integer_value

        # Publishers
        self.image_pub = self.create_publisher(Image, '/synthetic_camera/image_raw', 10)
        self.camera_info_pub = self.create_publisher(CameraInfo, '/synthetic_camera/camera_info', 10)
        self.detections_pub = self.create_publisher(Detection2DArray, '/synthetic_detections', 10)

        # CV Bridge
        self.bridge = CvBridge()

        # Load dataset
        self.load_dataset()

        # Timer for publishing
        self.timer = self.create_timer(1.0/self.publish_rate, self.publish_frame)
        self.current_frame = 0

    def load_dataset(self):
        """Load dataset information from manifest"""
        manifest_path = os.path.join(self.dataset_path, 'dataset_info.json')
        if os.path.exists(manifest_path):
            with open(manifest_path, 'r') as f:
                self.dataset_info = json.load(f)
        else:
            self.get_logger().warn(f"Manifest not found at {manifest_path}")
            self.dataset_info = {"total_frames": 0}

    def publish_frame(self):
        """Publish current frame data"""
        if self.current_frame >= self.dataset_info.get("total_frames", 0):
            self.current_frame = 0  # Loop back to start

        # Load frame data
        frame_path = os.path.join(
            self.dataset_path,
            'images',
            f"frame_{self.current_frame:06d}.png"
        )

        annotation_path = os.path.join(
            self.dataset_path,
            'labels',
            f"frame_{self.current_frame:06d}.json"
        )

        if os.path.exists(frame_path):
            # Load and publish image
            pil_image = PILImage.open(frame_path)
            cv_image = np.array(pil_image)
            ros_image = self.bridge.cv2_to_imgmsg(cv_image, encoding="bgr8")
            ros_image.header.stamp = self.get_clock().now().to_msg()
            ros_image.header.frame_id = "synthetic_camera"
            self.image_pub.publish(ros_image)

        if os.path.exists(annotation_path):
            with open(annotation_path, 'r') as f:
                annotation_data = json.load(f)

            # Publish camera info
            camera_info = CameraInfo()
            camera_info.header.stamp = self.get_clock().now().to_msg()
            camera_info.header.frame_id = "synthetic_camera"
            camera_info.width = annotation_data["camera_intrinsics"]["width"]
            camera_info.height = annotation_data["camera_intrinsics"]["height"]
            camera_info.k = [
                annotation_data["camera_intrinsics"]["fx"], 0.0, annotation_data["camera_intrinsics"]["cx"],
                0.0, annotation_data["camera_intrinsics"]["fy"], annotation_data["camera_intrinsics"]["cy"],
                0.0, 0.0, 1.0
            ]
            self.camera_info_pub.publish(camera_info)

        self.current_frame += 1

def main(args=None):
    rclpy.init(args=args)
    loader = SyntheticDatasetLoader()
    rclpy.spin(loader)
    loader.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Best Practices for Dataset Export

### Quality Assurance

```python
# quality_assurance.py
import os
import json
from PIL import Image
import numpy as np

class DatasetQualityChecker:
    def __init__(self, dataset_path):
        self.dataset_path = dataset_path

    def check_integrity(self):
        """Check dataset integrity"""
        issues = []

        # Check if required directories exist
        required_dirs = ["images", "labels", "depth", "segmentation"]
        for dir_name in required_dirs:
            dir_path = os.path.join(self.dataset_path, dir_name)
            if not os.path.exists(dir_path):
                issues.append(f"Missing directory: {dir_path}")

        # Check for matching files
        image_files = set([f for f in os.listdir(os.path.join(self.dataset_path, "images")) if f.endswith(('.png', '.jpg', '.jpeg'))])
        label_files = set([f.replace('.png', '.json').replace('.jpg', '.json').replace('.jpeg', '.json')
                          for f in image_files])

        # Check if all labels exist
        labels_dir = os.path.join(self.dataset_path, "labels")
        existing_labels = set(os.listdir(labels_dir))

        missing_labels = label_files - existing_labels
        if missing_labels:
            issues.append(f"Missing labels for images: {missing_labels}")

        return issues

    def validate_annotations(self):
        """Validate annotation format and content"""
        issues = []

        labels_dir = os.path.join(self.dataset_path, "labels")
        for label_file in os.listdir(labels_dir):
            if label_file.endswith('.json'):
                label_path = os.path.join(labels_dir, label_file)
                try:
                    with open(label_path, 'r') as f:
                        annotation = json.load(f)

                    # Check required fields
                    required_fields = ["frame_id", "image_path", "annotations"]
                    for field in required_fields:
                        if field not in annotation:
                            issues.append(f"Missing field '{field}' in {label_file}")

                    # Check annotation format
                    if "annotations" in annotation:
                        for obj in annotation["annotations"].get("objects", []):
                            required_obj_fields = ["class", "bbox"]
                            for field in required_obj_fields:
                                if field not in obj:
                                    issues.append(f"Missing object field '{field}' in {label_file}")

                except json.JSONDecodeError:
                    issues.append(f"Invalid JSON in {label_file}")

        return issues

    def run_all_checks(self):
        """Run all quality checks"""
        integrity_issues = self.check_integrity()
        annotation_issues = self.validate_annotations()

        all_issues = integrity_issues + annotation_issues

        if all_issues:
            print("Quality check issues found:")
            for issue in all_issues:
                print(f"  - {issue}")
        else:
            print("All quality checks passed!")

        return len(all_issues) == 0

# Example usage
def validate_synthetic_dataset():
    checker = DatasetQualityChecker("./synthetic_humanoid_dataset")
    is_valid = checker.run_all_checks()
    return is_valid
```

These examples provide comprehensive approaches to exporting synthetic datasets from Isaac Sim in various formats suitable for training perception models in Isaac ROS. Each example demonstrates different aspects of the export process, from basic file structure to complex format conversions and quality assurance.