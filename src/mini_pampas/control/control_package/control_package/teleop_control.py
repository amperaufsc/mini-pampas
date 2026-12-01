import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PointStamped
import termios
import tty
import sys
import threading
import select
import time

move_bindings = {
    'w': (1.0, 0.0),
    'a': (0.0, -0.1),
    'd': (0.0, 0.1)
}

def get_key(settings, timeout=0.05):
    tty.setraw(sys.stdin.fileno())
    rlist, _, _ = select.select([sys.stdin], [], [], timeout)
    if rlist:
        key = sys.stdin.read(1)
    else:
        key = ''
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key

def save_terminal_settings():
    return termios.tcgetattr(sys.stdin)

def restore_terminal_settings(old_settings):
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

def main():
    settings = save_terminal_settings()

    rclpy.init()
    
    node = rclpy.create_node('teleop_control')
    pub = node.create_publisher(PointStamped, '/planning/target_point', 10)

    spinner = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    spinner.start()

    x = 0.0
    y = 0.0

    last_key_time = 0.0
    hold_timeout = 0.4

    msg = PointStamped()
    
    try:
        while  True:
            key = get_key(settings, timeout=0.05)
            now = time.time()
            if key in move_bindings.keys():
                dx, dy = move_bindings[key]
                x += dx
                y += dy
                x = max(0.0, min(x, 1.0))
                y = max(-1.0, min(y, 1.0))
                last_key_time = now
            elif key == '\x03':
                break
            else:
                if(now-last_key_time)>hold_timeout:
                    x = 0.0
                    y = 0.0

            msg.point.x = x
            msg.point.y = y
            msg.point.z = 0.0

            pub.publish(msg)
    except Exception as e:
        print(e)
    finally:
        x = 0.0
        y = 0.0
        z = 0.0
        msg.point.x = x
        msg.point.y = y
        msg.point.z = z
        pub.publish(msg)
        rclpy.shutdown()
        restore_terminal_settings(settings)

if __name__ == '__main__':
    main()
