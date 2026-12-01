import rclpy
from geometry_msgs.msg import PointStamped
import termios
import tty
import sys
import threading
import select
import time

def get_key(settings, timeout=0.05):
    tty.setraw(sys.stdin.fileno())
    rlist, _, _ = select.select([sys.stdin], [], [], timeout)
    if rlist:
        key = sys.stdin.read(1)
    else:
        key = ''
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key

def main():
    settings = termios.tcgetattr(sys.stdin)
    rclpy.init()
    
    node = rclpy.create_node('teleop_control')
    pub = node.create_publisher(PointStamped, '/planning/target_point', 10)

    spinner = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    spinner.start()

    x = 0.0
    y = 0.0

    last_y_time = 0.0
    hold_timeout_y = 0.35  # Tempo para o volante voltar ao centro ao soltar A/D

    msg = PointStamped()
    print("W: andar | S: parar | Segure A/D: virar | Ctrl+C: sair")

    try:
        while rclpy.ok():
            key = get_key(settings, timeout=0.05)
            now = time.time()

            if key == 'w':
                x = 1.0
            elif key == 's':
                x = 0.0
                y = 0.0
            elif key == 'a':
                y = max(-1.0, y - 0.1)
                last_y_time = now
            elif key == 'd':
                y = min(1.0, y + 0.1)
                last_y_time = now
            elif key == '\x03':  # Ctrl+C
                break

            # Se soltou A ou D, apenas Y volta para 0.0; X mantém o estado atual
            if (now - last_y_time) > hold_timeout_y:
                y = 0.0

            msg.header.stamp = node.get_clock().now().to_msg()
            msg.point.x = x
            msg.point.y = y
            msg.point.z = 0.0
            pub.publish(msg)

    except Exception as e:
        print(e)
    finally:
        msg.header.stamp = node.get_clock().now().to_msg()
        msg.point.x = 0.0
        msg.point.y = 0.0
        msg.point.z = 0.0
        pub.publish(msg)
        rclpy.shutdown()
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)

if __name__ == '__main__':
    main()
