import glob
import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch_ros.actions import Node


def detect_serial_port():
    # 1. Raspberry Pi GPIO UART (only exists on Pi; prevents USB Arduinos from stealing the LiDAR port)
    if os.path.exists('/dev/serial0'):
        return '/dev/serial0'

    # 2. Laptop USB-to-Serial or Arduino adapter
    usb_ports = sorted(glob.glob('/dev/ttyUSB*')) + sorted(glob.glob('/dev/ttyACM*'))
    if usb_ports:
        return usb_ports[0]

    # 3. Fallback default
    return '/dev/ttyACM0'


def generate_launch_description():
    serial_port = detect_serial_port()
    print(f'[mini_pampas_bringup] Using LiDAR serial port: {serial_port}')

    sllidar = Node(
        package='sllidar_ros2',
        executable='sllidar_node',
        name='sllidar_node',
        output='screen',
        respawn=True,
        respawn_delay=1.5,
        parameters=[{
            'channel_type': 'serial',
            'serial_port': serial_port,
            'serial_baudrate': 115200,
            'frame_id': 'laser_frame',
            'inverted': True,  # LiDAR is mounted upside down; flips scan so +y stays left
            'angle_compensate': True,
            'scan_mode': '',
        }],
    )

    perception = ExecuteProcess(
        cmd=[
            '/usr/bin/python3',
            '/mini_pampas/src/mini_pampas/perception/ros/perception_node.py',
            '--ros-args',
            '-p', 'min_range:=0.10',
            '-p', 'max_range:=1.0',
            '-p', 'cluster_thresh:=0.08',
            '-p', 'max_cone_width:=0.20',
        ],
        output='screen',
    )

    return LaunchDescription([
        sllidar,
        TimerAction(period=3.0, actions=[perception]),
    ])