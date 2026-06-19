# chmp_inference

ROS2 (ament_python) package that runs the **conformal human motion prediction** pipeline
in real time on streamed RGB-D images: 2D pose estimation with uncertainty, 3D lifting via
depth, future motion prediction, and out-of-distribution (OOD) scoring.

It is the ROS2 integration layer for the core methodology in
[`conformal_human_motion_prediction`](https://github.com/JakobThumm/conformal_human_motion_prediction).
A runnable workspace (docker, `.repos`, model mounting) is assembled by
[`chmp_workspace`](https://github.com/JakobThumm/chmp_workspace).

## Dependencies

ROS2 packages (resolved via `rosdep` / your ROS distro):

- `rclpy`, `sensor_msgs`, `std_msgs`, `cv_bridge`, `message_filters`, `tf2_ros`
- `uq_msgs` — the custom message package (`Pose2D`, `Pose3D`, `MotionPrediction`).
  Build it in the same workspace before/with this package.

Python library (NOT a ROS dependency — has no rosdistro key):

- `conformal_human_motion_prediction` — the core JAX/PyTorch methodology providing the
  pose-estimation, motion-prediction and OOD inference helpers the nodes import.
  It must be installed (`pip install -e <core repo>`) into the **same Python environment**
  that sources this ROS2 overlay. `chmp_workspace` does this in its entrypoint. It is listed
  in `setup.py`'s `install_requires` for documentation only — colcon/ament does not resolve it.

## Building

This package is meant to be built inside the workspace assembled by `chmp_workspace`:

```bash
# in the ROS2 workspace, with the core lib pip-installed into the env
colcon build --symlink-install --packages-select uq_msgs        # messages first
colcon build --symlink-install --packages-select chmp_inference
source install/setup.bash
```

## Nodes

- **`pose_pipeline`** (`pose_pipeline_node.py`) — single-frame pipeline. Supports `rgbd`
  mode (single RGB-D camera, depth lifting) and a `stereo` scaffold.
- **`pose_pipeline_with_queue`** (`pose_pipeline_with_queue_node.py`) — RGB-D-only,
  queue + worker-thread variant that batches frames accumulated while inference is busy.

## Launch

```bash
ros2 launch chmp_inference pose_pipeline.launch.py model_root:=/path/to/models_root
ros2 launch chmp_inference pose_pipeline_with_queue.launch.py enable_ood:=true model_root:=/path/to/models_root
```

A full `--params-file` example for `pose_pipeline` is in `config/pose_pipeline.yaml`.

## Key parameters

- **`model_root`** (default `''`) — directory prepended (via `os.path.join`) to the relative
  model paths below. Set it to the mounted core-repo models dir. **Absolute model paths pass
  through unchanged**, so you can also give fully-qualified paths and leave `model_root` empty.
- `yolo_model` — YOLO pose model (passed straight to `YOLO(...)`, not joined with `model_root`).
- `motion_model_path`, `motion_score_fn_path`, `camera_params_path` — relative model paths
  resolved against `model_root`.
- `mode` (`rgbd`/`stereo`), `device` (`cuda`/`cpu`), `enable_ood`, `enable_tracking`,
  `depth_uncertainty`, `stream_reliable`, camera topics, TF frames, output topics.

## Topics

Publishes (`uq_msgs`):

- `/uq/pose_2d` (`Pose2D`) — 2D keypoints + uncertainty + OOD.
- `/uq/pose_3d` (`Pose3D`) — 3D joints + covariance + OOD, in the `world` frame.
- `/uq/motion_prediction` (`MotionPrediction`) — predicted future motion, covariance and
  conformal set radius.

Subscribes (RGB-D mode): compressed color + depth streams and `CameraInfo` (intrinsics),
plus TF for the camera-to-world transform.

The published arrays are flattened. See [docs/consuming_messages.md](docs/consuming_messages.md)
for field shapes, a runnable subscriber that reshapes them, and `rgbd` vs `stereo` mode guidance.

## License

MIT — see [LICENSE](LICENSE).
