# Consuming the output messages

The nodes publish `uq_msgs` messages whose array fields are **flattened**. This guide gives the
shapes and a runnable subscriber that reshapes them back, plus when to pick `rgbd` vs `stereo` mode.

## Message shapes

### `Pose3D` (`/uq/pose_3d`)
- `points_3d` — 3D joint positions, `[n_joints, 3]` flattened to `[n_joints*3]`.
  Joint order (13): Nose, LShoulder, RShoulder, LElbow, RElbow, LWrist, RWrist, LHip, RHip,
  LKnee, RKnee, LAnkle, RAnkle.
- `covariance_3d` — per-joint covariance, `[n_joints, 3, 3]` flattened to `[n_joints*9]`.
- `is_ood` — out-of-distribution flag.
- `human_detected` — whether a human was found in the frame.

### `MotionPrediction` (`/uq/motion_prediction`)
- `motion_predicted` — predicted future poses, `[prediction_horizon_length, n_joints, 3]` flattened.
- `motion_covariance` — uncertainty, `[prediction_horizon_length, n_joints, 3, 3]` flattened.
- `set_radius` — conformal set radius per joint, `[prediction_horizon_length, n_joints]` flattened.
- `is_valid` — whether the prediction is backed by enough good poses.

## Python subscriber

```python
import rclpy
from rclpy.node import Node
from uq_msgs.msg import Pose3D, MotionPrediction
import numpy as np


class DataSubscriber(Node):
    def __init__(self):
        super().__init__('data_subscriber')
        self.create_subscription(Pose3D, '/uq/pose_3d', self.pose_callback, 10)
        self.create_subscription(MotionPrediction, '/uq/motion_prediction', self.motion_callback, 10)

    def pose_callback(self, msg):
        points = np.array(msg.points_3d).reshape(msg.n_joints, 3)
        covariance = np.array(msg.covariance_3d).reshape(msg.n_joints, 3, 3)
        self.get_logger().info(
            f"Pose: OOD={msg.is_ood}, human={msg.human_detected}, nose={points[0]}")

    def motion_callback(self, msg):
        motion = np.array(msg.motion_predicted).reshape(
            msg.prediction_horizon_length, msg.n_joints, 3)
        radius = np.array(msg.set_radius).reshape(
            msg.prediction_horizon_length, msg.n_joints)
        self.get_logger().info(
            f"Motion: valid={msg.is_valid}, OOD={msg.is_ood}, t=1 -> {motion[0]}")


def main():
    rclpy.init()
    rclpy.spin(DataSubscriber())
    rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## Monitoring from the CLI

```bash
ros2 topic echo /uq/pose_3d
ros2 topic echo /uq/motion_prediction
ros2 topic hz /uq/pose_3d            # frame rate
ros2 node info /pose_pipeline_node
ros2 param list /pose_pipeline_node
```

## `rgbd` vs `stereo` mode

- Use **`rgbd`** (single RGB-D camera, depth-based 3D lifting) for indoor scenes with subjects
  roughly 0.3–10 m away. This is the fully-supported path; it derives camera intrinsics from
  `CameraInfo` and propagates 2D uncertainty to 3D via the depth Jacobian.
- Use **`stereo`** (two RGB cameras, triangulation) for longer range or outdoor scenes, or when a
  stereo rig already exists. Keep the two cameras time-synced (<50 ms) for good triangulation.

## Notes

- The pipeline processes every 2nd frame by design, and needs ~50 frames of history before motion
  predictions become `is_valid`.
- CUDA gives a large speedup over CPU; fall back with `device:=cpu` if the GPU is out of memory.
