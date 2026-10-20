"""Runtime test for task_010_husky_stress_test.

The graded artifact is launch/spawn_husky_launch.py: a ROS2 Python launch
file translated from husky_gazebo/launch/spawn_husky.launch (ROS1). This test
actually runs it with `ros2 launch` and checks real, observable behavior --
not just "the process didn't crash":

1. `ros2 launch` is started as a real subprocess.
2. We poll `ros2 node list --no-daemon` (bypassing the stale ros2-cli daemon
   cache, which otherwise can report an empty graph) until both expected
   nodes are up.
3. We call robot_state_publisher's own parameter service (rcl_interfaces/
   GetParameters) to confirm `robot_description` was actually populated by
   running our xacro stand-in on husky.gazebo.xacro through the launch
   file's Command substitution -- not left empty or hardcoded.
4. We subscribe to /spawn_status and confirm the stub spawn node reports
   'SPAWNED:mobile_base', which only happens once it has independently
   fetched a valid robot_description from robot_state_publisher over the
   ROS2 parameter service -- i.e. the two nodes are actually wired together,
   not just coincidentally both alive.
5. We re-launch with model_name:=rover to confirm the launch argument is
   really plumbed through to the spawned node (not hardcoded).
6. Teardown sends SIGINT directly to the `ros2 launch` process (NOT to a
   detached process group -- ros2 launch puts each node it starts in its
   own session, so process-group signaling misses them; only a direct
   signal to the launch process itself reaches its internal shutdown
   machinery, which then cleanly stops every node it started).
"""

import signal
import subprocess
import time

import pytest
import rclpy
from std_msgs.msg import String


PACKAGE = 'task_010_husky_stress_test'
LAUNCH_FILE = 'spawn_husky_launch.py'


def _ros2_node_list():
    try:
        out = subprocess.run(
            ['ros2', 'node', 'list', '--no-daemon'],
            capture_output=True, text=True, timeout=15,
        )
        return [l for l in out.stdout.splitlines() if l.strip()]
    except Exception:
        return []


def _wait_for_nodes(expected, proc, timeout=45.0):
    deadline = time.time() + timeout
    seen = set()
    while time.time() < deadline:
        if proc.poll() is not None:
            out = proc.stdout.read() if proc.stdout else ''
            pytest.fail(f"ros2 launch exited early (code {proc.returncode}):\n{out}")
        seen = set(_ros2_node_list())
        if all(n in seen for n in expected):
            return True, seen
        time.sleep(1.0)
    return False, seen


def _start_launch(extra_args=None):
    cmd = ['ros2', 'launch', PACKAGE, LAUNCH_FILE] + (extra_args or [])
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def _stop_launch(proc):
    if proc is None or proc.poll() is not None:
        return
    try:
        proc.send_signal(signal.SIGINT)
        proc.wait(timeout=15)
    except Exception:
        try:
            proc.kill()
            proc.wait(timeout=10)
        except Exception:
            pass
    # Safety net: ros2 launch is supposed to cascade shutdown to everything
    # it started, but if it doesn't, don't leave zombies for the next test.
    subprocess.run(['pkill', '-9', '-f', 'robot_state_publisher.*task_010'],
                    capture_output=True)
    subprocess.run(['pkill', '-9', '-f', 'spawn_model_stub'], capture_output=True)


@pytest.fixture(scope='module', autouse=True)
def ros_ctx():
    rclpy.init()
    yield
    rclpy.shutdown()


@pytest.fixture
def launched():
    proc = _start_launch()
    try:
        ok, seen = _wait_for_nodes(['/robot_state_publisher', '/spawn_husky_model'], proc)
        assert ok, f"expected nodes never came up, saw: {seen}"
        yield proc
    finally:
        _stop_launch(proc)


def _get_robot_description(timeout=30.0):
    """Call /robot_state_publisher/get_parameters directly, like spawn_model_stub does."""
    from rcl_interfaces.srv import GetParameters

    node = rclpy.create_node('test_param_probe')
    try:
        cli = node.create_client(GetParameters, '/robot_state_publisher/get_parameters')
        if not cli.wait_for_service(timeout_sec=timeout):
            pytest.fail("robot_state_publisher/get_parameters service never appeared")

        req = GetParameters.Request()
        req.names = ['robot_description']
        deadline = time.time() + timeout
        while time.time() < deadline:
            future = cli.call_async(req)
            rclpy.spin_until_future_complete(node, future, timeout_sec=5.0)
            if future.done() and future.result() is not None and future.result().values:
                value = future.result().values[0].string_value
                if value:
                    return value
            time.sleep(1.0)
        pytest.fail("robot_description parameter never became non-empty")
    finally:
        node.destroy_node()


def test_robot_description_populated_from_xacro(launched):
    """robot_state_publisher's robot_description must be the real xacro output,
    not empty and not a hardcoded stand-in -- i.e. the launch file's Command
    substitution actually ran our xacro stand-in on husky.gazebo.xacro."""
    desc = _get_robot_description()
    assert 'imu_controller' in desc, "output missing IMU gazebo plugin from husky.gazebo.xacro"
    assert 'gps_controller' in desc, "output missing GPS gazebo plugin from husky.gazebo.xacro"
    assert 'base_link' in desc


def test_spawn_reports_success_once_description_ready(launched):
    """The stub spawn node only announces SPAWNED after it independently
    fetched a valid robot_description -- this proves the launch file wired
    robot_state_publisher and the spawn node together, not just started both."""
    node = rclpy.create_node('test_spawn_status_subscriber')
    received = []
    try:
        node.create_subscription(String, '/spawn_status', lambda m: received.append(m.data), 10)
        deadline = time.time() + 30.0
        while time.time() < deadline and not any(m.startswith('SPAWNED:') for m in received):
            rclpy.spin_once(node, timeout_sec=0.5)
        assert any(m.startswith('SPAWNED:') for m in received), \
            f"spawn node never reported success, saw: {received}"
        assert 'SPAWNED:mobile_base' in received, \
            f"expected model name 'mobile_base' (default), saw: {received}"
    finally:
        node.destroy_node()


def test_model_name_argument_is_plumbed_through():
    """Launching with model_name:=rover must change the spawned model's
    reported name -- proves the launch argument isn't hardcoded."""
    proc = _start_launch(['model_name:=rover'])
    try:
        ok, seen = _wait_for_nodes(['/robot_state_publisher', '/spawn_husky_model'], proc)
        assert ok, f"expected nodes never came up, saw: {seen}"

        node = rclpy.create_node('test_spawn_status_subscriber_rover')
        received = []
        try:
            node.create_subscription(String, '/spawn_status', lambda m: received.append(m.data), 10)
            deadline = time.time() + 30.0
            while time.time() < deadline and 'SPAWNED:rover' not in received:
                rclpy.spin_once(node, timeout_sec=0.5)
            assert 'SPAWNED:rover' in received, \
                f"expected model name 'rover' to be plumbed through, saw: {received}"
        finally:
            node.destroy_node()
    finally:
        _stop_launch(proc)


def test_no_leftover_processes_after_teardown():
    """After we signal the launch process to stop, nothing from this task
    should remain in `ros2 node list` -- guards against zombie nodes leaking
    into later tests/tasks."""
    proc = _start_launch()
    ok, _ = _wait_for_nodes(['/robot_state_publisher', '/spawn_husky_model'], proc)
    assert ok
    _stop_launch(proc)
    time.sleep(2.0)
    seen = set(_ros2_node_list())
    assert '/robot_state_publisher' not in seen
    assert '/spawn_husky_model' not in seen
