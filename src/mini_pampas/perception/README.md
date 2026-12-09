## Perception

This package is part of the autonomous driving stack for **mini-pampas** (an RC crawler platform). It implements the 2D LiDAR perception pipeline, taking raw laser scan data from an RPLIDAR A1M8 and outputting detected cone positions in the sensor's local coordinate frame (`laser_frame`).

## Hardware

- **Perception Sensor:** Slamtec RPLIDAR A1M8 — 360° 2D line-scan LiDAR, 0.15–12 m range, up to 8,000 samples/sec, 115200 baud UART.
- **Connection:** Direct GPIO UART (`/dev/ttyAMA0` on Raspberry Pi 4) with `MOTOCTL` enabled.
- **ROS 2 Driver:** `sllidar_ros2` (SLLIDAR SDK v2.1.0)

### Raspberry Pi 4 UART Pinout

| LiDAR Pin | Signal | Raspberry Pi 4 Pin | GPIO / Function |
| :--- | :--- | :--- | :--- |
| **TX** (~3.3V idle) | Data Out | **Pin 10** | `GPIO15 (RXD0)` |
| **RX** (~0V idle) | Data In | **Pin 8** | `GPIO14 (TXD0)` |
| **GND** | Ground | **Pin 6** | `GND` |
| **5V / VMOTO** | Power | **Pin 2 / 4** (or 5V BEC) | `5V` |
| **MOTOCTL** | Motor Enable | **Pin 1** (if not using USB DTR) | `3.3V` |

## Software

- **Middleware:** ROS 2 Humble
- **Environment & Dependency Management:** `uv`
- **Containerization:** Docker
- **Visualization:** Foxglove Studio (via `foxglove_bridge`)

## Processing Pipeline

The perception module treats cone detection as a purely spatial 2D clustering problem:

1. **Filtering:** Crop the raw 360° scan by minimum/maximum distance (`min_range`, `max_range`) and angular Field of View (FOV) to discard noise, self-hits from the chassis, and irrelevant background geometry.
2. **Polar-to-Cartesian Conversion:** Project valid $(r, \theta)$ measurements into 2D $(x, y)$ coordinates in `laser_frame` (with `inverted: True` in the LiDAR driver to account for upside-down mounting so $+y$ stays left).
3. **Clustering:** Group consecutive points into candidate objects using Euclidean distance / angular-gap thresholding (`cluster_thresh`), filtering out clusters whose point count or physical width exceeds `max_cone_width`.
4. **Centroid & Distance Estimation:** Compute the geometric centroid $(x, y)$ and Euclidean distance $\sqrt{x^2 + y^2}$ for each valid cone cluster.

## Structure

```text
perception
├── perception
│   ├── cone_detector.py
│   └── __init__.py
└── ros
    └── perception_node.py
```

## `perception_node` and `cone_detector`

Following standard ROS 2 and Object-Oriented Programming (OOP) practices, core detection algorithms are decoupled from ROS 2 middleware communication:

- **`cone_detector.py`:** Framework-agnostic class (`ConeDetector` and `DetectorConfig`) that accepts raw range/angle arrays and thresholds, returning structured cone detections. Decoupled from ROS for straightforward unit testing.
- **`perception_node.py`:** Thin ROS 2 wrapper (`perception` node) that subscribes to `/scan`, passes scan data to `ConeDetector`, and publishes detected cone positions.

## ROS 2 Interfaces

### Subscribed Topics
- **`/scan`**
  - **Message Type:** `sensor_msgs/msg/LaserScan`
  - **Publisher:** `sllidar_node` (`sllidar_ros2`)
  - **Description:** Raw 360° 2D distance measurements and scan metadata (`angle_min`, `angle_increment`, `ranges`).

### Published Topics
- **`/perception/cones`**
  - **Message Type:** `geometry_msgs/msg/PoseArray`
  - **Description:** Estimated 2D positions $(x, y)$ of detected cones in `laser_frame`.

### Node Parameters (`perception_node.py`)
- `min_range` (default: `0.15` m) — Minimum valid LiDAR scan distance.
- `max_range` (default: `1.0` m) — Maximum valid LiDAR scan distance.
- `cluster_thresh` (default: `0.20` m) — Maximum point-to-point distance within a single cluster.
- `max_cone_width` (default: `0.20` m) — Maximum physical width allowed for a valid cone cluster.

## Running

### 1. Host Prerequisites (Raspberry Pi 4)
Ensure hardware UART is enabled in `/boot/firmware/config.txt` (`enable_uart=1` and `dtoverlay=disable-bt`), serial console is disabled in `/boot/firmware/cmdline.txt`, and `/dev/ttyAMA0` is passed into the Docker container.

### 2. Build the Workspace (Inside Docker)
```bash
cd /mini_pampas
source /opt/ros/humble/setup.bash
colcon build --packages-select sllidar_ros2
source /mini_pampas/install/setup.bash
```

### 3. Launch LiDAR & Perception

Export the `perception` package path so `perception_node.py` can import `ConeDetector`, then run `bringup_launch.py`:

```bash
export PYTHONPATH="/mini_pampas/src/mini_pampas/perception:${PYTHONPATH}"
ros2 launch /mini_pampas/src/mini_pampas/bringup/bringup_launch.py
```

### 4. Verify Topics

```bash
ros2 topic hz /scan
ros2 topic echo /perception/cones
```

## 5. Validation & Visualization

Benchtop validation test with the RPLIDAR A1M8 surrounded by four track cones (two blue, two yellow) and the corresponding real-time cone pose detections (`/perception/cones`) visualized in Foxglove Studio:

**Benchtop Test Setup**

<img src="images/benchtop_cone_test_setup.jpg" alt="Benchtop Cone Detection Setup" width="70%" heigth="70%"/>

**Foxglove Studio 3D Detections**

<img src="images/foxglove_cone_detections.png" alt="Foxglove Studio Cone Detections" width="70%" heigth="70%"/>

## Extra Notes

As this project will be set aside for the time being and this will be the final version of the code section for perception, I'll add a few pointers here:
- The coordinates of the cones in the PoseArray message are not inverted when published, meaning the perception node already solves that problem by using the ```Inverted: True``` parameter; 
- Because perception node is stateless, every new message in ```/perception/cones``` could change the `poses[0]` index in case a cone gets in or out of the FOV.
- Lastly, the X coordinate points straight forward, Y points to the left of the LiDAR ( +y to the left and -y to the right) and Z is fixed at `0.0` in the code.
