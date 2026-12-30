"""PyBullet 付属のクルマロボット（racecar）を表示し、キーボードで操縦するサンプル。

日経クロステック連載「『PyBullet』でロボットシミュレーション」第2回（Issue #12）。
駆動方式は後輪駆動（2WD）。矢印キーで操作し、ESC または q で終了する。
"""

import time

import pybullet as p
import pybullet_data

TIME_STEP = 1.0 / 240.0
SUBSTEPS = 4
LOOP_INTERVAL = TIME_STEP * SUBSTEPS  # 60Hz で 4 ステップずつ進める（実時間等倍）
GRAVITY_Z = -9.81

DRIVE_JOINT_NAMES = (
    "left_rear_wheel_joint",
    "right_rear_wheel_joint",
)
FREE_WHEEL_JOINT_NAMES = (
    "left_front_wheel_joint",
    "right_front_wheel_joint",
)
STEERING_JOINT_NAMES = (
    "left_steering_hinge_joint",
    "right_steering_hinge_joint",
)

MAX_WHEEL_VELOCITY = 30.0  # rad/s
MAX_DRIVE_FORCE = 40.0
MAX_STEER_ANGLE = 0.5  # rad (URDF上限は ±1.0 rad)
MAX_STEER_FORCE = 10.0

KEY_ESC = 27
KEY_Q = ord("q")
KEY_W = ord("w")
KEY_S = ord("s")
KEY_A = ord("a")
KEY_D = ord("d")


def resolve_joints(
    robot_id: int,
    drive_names: tuple[str, ...] = DRIVE_JOINT_NAMES,
    steering_names: tuple[str, ...] = STEERING_JOINT_NAMES,
    free_wheel_names: tuple[str, ...] = FREE_WHEEL_JOINT_NAMES,
) -> tuple[list[int], list[int], list[int]]:
    """p.getJointInfo で関節名から駆動輪・操舵・従動輪のインデックスを解決する。"""
    name_to_index: dict[str, int] = {}
    num_joints = p.getNumJoints(robot_id)
    for joint_index in range(num_joints):
        info = p.getJointInfo(robot_id, joint_index)
        joint_name = info[1].decode("utf-8")
        name_to_index[joint_name] = joint_index

    all_names = (*drive_names, *steering_names, *free_wheel_names)
    missing = [n for n in all_names if n not in name_to_index]
    if missing:
        raise RuntimeError(f"必要な関節が URDF に見つかりません: {missing}")

    drive_joints = [name_to_index[n] for n in drive_names]
    steering_joints = [name_to_index[n] for n in steering_names]
    free_wheel_joints = [name_to_index[n] for n in free_wheel_names]
    return drive_joints, steering_joints, free_wheel_joints


def disable_free_wheel_motors(robot_id: int, free_wheel_joints: list[int]) -> None:
    """従動輪（前輪）の初期速度0ブレーキを無効化し、フリー回転にする。"""
    for joint_index in free_wheel_joints:
        p.setJointMotorControl2(
            bodyUniqueId=robot_id,
            jointIndex=joint_index,
            controlMode=p.VELOCITY_CONTROL,
            targetVelocity=0.0,
            force=0.0,
        )


def update_pressed_keys(pressed: set[int], events: dict[int, int]) -> set[int]:
    """p.getKeyboardEvents() の結果で現在押下中のキー集合を更新する。"""
    for key, state in events.items():
        if state & (p.KEY_WAS_TRIGGERED | p.KEY_IS_DOWN):
            pressed.add(key)
        if state & p.KEY_WAS_RELEASED:
            pressed.discard(key)
    return pressed


def compute_control(pressed: set[int]) -> tuple[float, float, bool]:
    """押下中キー集合から (目標車輪速度, 目標操舵角, 終了フラグ) を計算する。

    macOS の PyBullet GUI では矢印キーが `unknown keycode` になる場合があるため、
    WASD キーでも同じ操作ができるように併用する。
    """
    if KEY_ESC in pressed or KEY_Q in pressed:
        return 0.0, 0.0, True

    target_velocity = 0.0
    if p.B3G_UP_ARROW in pressed or KEY_W in pressed:
        target_velocity += MAX_WHEEL_VELOCITY
    if p.B3G_DOWN_ARROW in pressed or KEY_S in pressed:
        target_velocity -= MAX_WHEEL_VELOCITY

    steering_angle = 0.0
    if p.B3G_LEFT_ARROW in pressed or KEY_A in pressed:
        steering_angle += MAX_STEER_ANGLE
    if p.B3G_RIGHT_ARROW in pressed or KEY_D in pressed:
        steering_angle -= MAX_STEER_ANGLE

    return target_velocity, steering_angle, False


def apply_control(
    robot_id: int,
    drive_joints: list[int],
    steering_joints: list[int],
    target_velocity: float,
    steering_angle: float,
) -> None:
    """駆動輪に速度制御、操舵ヒンジに位置制御を適用する。"""
    for joint_index in drive_joints:
        p.setJointMotorControl2(
            bodyUniqueId=robot_id,
            jointIndex=joint_index,
            controlMode=p.VELOCITY_CONTROL,
            targetVelocity=target_velocity,
            force=MAX_DRIVE_FORCE,
        )
    for joint_index in steering_joints:
        p.setJointMotorControl2(
            bodyUniqueId=robot_id,
            jointIndex=joint_index,
            controlMode=p.POSITION_CONTROL,
            targetPosition=steering_angle,
            force=MAX_STEER_FORCE,
        )


def print_joint_summary(
    robot_id: int,
    drive_joints: list[int],
    steering_joints: list[int],
    free_wheel_joints: list[int],
) -> None:
    """確認した駆動・操舵・従動輪の関節情報を標準出力に表示する。"""
    print("確認した関節情報（racecar/racecar.urdf）:")
    groups = (
        ("駆動輪", drive_joints),
        ("操舵", steering_joints),
        ("従動輪(free)", free_wheel_joints),
    )
    for label, indices in groups:
        for idx in indices:
            info = p.getJointInfo(robot_id, idx)
            name = info[1].decode("utf-8")
            print(f"  [{label}] index={idx} name={name}")


def main() -> None:
    """GUI モードで racecar を表示し、キーボードで操縦する。"""
    physics_client = p.connect(p.GUI)
    try:
        # w/s/a/d が PyBullet GUI 標準ショートカット（ワイヤーフレーム等）に奪われるのを防ぐ
        p.configureDebugVisualizer(p.COV_ENABLE_KEYBOARD_SHORTCUTS, 0)
        p.resetDebugVisualizerCamera(
            cameraDistance=2.0,
            cameraYaw=50.0,
            cameraPitch=-35.0,
            cameraTargetPosition=[0.0, 0.0, 0.2],
        )
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, GRAVITY_Z)
        p.loadURDF("plane.urdf")
        car_id = p.loadURDF("racecar/racecar.urdf", [0, 0, 0.2])

        drive_joints, steering_joints, free_wheel_joints = resolve_joints(car_id)
        disable_free_wheel_motors(car_id, free_wheel_joints)
        print_joint_summary(car_id, drive_joints, steering_joints, free_wheel_joints)
        print(
            "操作方法: W/↑ 前進 / S/↓ 後進 / A/← 左折 / D/→ 右折（W/Sと同時押しで旋回）/ ESC・q 終了"
        )

        pressed_keys: set[int] = set()
        prev_control: tuple[float, float] | None = None
        while p.isConnected(physics_client):
            try:
                events = p.getKeyboardEvents()
                update_pressed_keys(pressed_keys, events)
                target_velocity, steering_angle, should_quit = compute_control(
                    pressed_keys
                )
                if should_quit:
                    break

                current_control = (target_velocity, steering_angle)
                if current_control != prev_control:
                    print(
                        f"[操作] 速度={target_velocity:+.1f} rad/s, "
                        f"操舵={steering_angle:+.2f} rad"
                    )
                    prev_control = current_control

                apply_control(
                    car_id,
                    drive_joints,
                    steering_joints,
                    target_velocity,
                    steering_angle,
                )
                for _ in range(SUBSTEPS):
                    p.stepSimulation()
                time.sleep(LOOP_INTERVAL)
            except p.error:
                # ESC キーやウィンドウ閉鎖で物理サーバーが先に切断された場合は正常終了する
                if not p.isConnected(physics_client):
                    break
                raise
    except KeyboardInterrupt:
        pass
    finally:
        if p.isConnected(physics_client):
            p.disconnect(physics_client)


if __name__ == "__main__":
    main()
