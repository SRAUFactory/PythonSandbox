"""PyBullet 付属の cartpole.urdf を PID 制御で倒立維持するサンプル。

日経クロステック連載「『PyBullet』でロボットシミュレーション」第3回（Issue #13）。
角度 PID 制御に弱い台車位置・速度フィードバックを組み合わせ、初期傾きからの
倒立維持および外乱印加後の復帰を確認する。
"""

import time

import pybullet as p
import pybullet_data

TIME_STEP = 1.0 / 240.0
SUBSTEPS = 4
LOOP_INTERVAL = TIME_STEP * SUBSTEPS  # 60Hz で 4 ステップずつ進める（実時間等倍）
GRAVITY_Z = -9.81

CART_JOINT_NAME = "slider_to_cart"
POLE_JOINT_NAME = "cart_to_pole"

INITIAL_POLE_ANGLE = 0.15  # rad（約 8.6°）
DURATION_SECONDS = 10.0

# 外乱設定（開始 5.0 秒後から 0.1 秒間、台車に力を印加）
DISTURBANCE_START = 5.0
DISTURBANCE_DURATION = 0.1
DISTURBANCE_FORCE = 25.0  # N

# 角度 PID ゲイン（正方向 force で振子角は負方向に動くため、angle_error = pole_angle - target）
KP_ANGLE = 120.0
KI_ANGLE = 5.0
KD_ANGLE = 18.0
INTEGRAL_LIMIT = 1.0

# 台車位置・速度を中央付近へ戻す外側フィードバック（目標角度へのオフセット）
KP_CART_POS = 0.03
KD_CART_VEL = 0.05
MAX_TARGET_ANGLE_OFFSET = 0.15  # rad

MAX_CART_FORCE = 100.0  # N

KEY_ESC = 27
KEY_Q = ord("q")


def clamp(value: float, low: float, high: float) -> float:
    """値を [low, high] の範囲に制限する。"""
    return max(low, min(high, value))


class PIDController:
    """アンチワインドアップ（積分クランプ）付き PID 制御器。"""

    def __init__(
        self,
        kp: float,
        ki: float,
        kd: float,
        integral_limit: float = INTEGRAL_LIMIT,
    ) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.integral_limit = integral_limit
        self.integral = 0.0

    def reset(self) -> None:
        """積分状態をリセットする。"""
        self.integral = 0.0

    def update(self, error: float, derivative: float, dt: float) -> float:
        """偏差・微分値・刻み時間から制御出力を計算する。"""
        self.integral = clamp(
            self.integral + error * dt,
            -self.integral_limit,
            self.integral_limit,
        )
        return self.kp * error + self.ki * self.integral + self.kd * derivative


def resolve_joints(robot_id: int) -> tuple[int, int]:
    """p.getJointInfo で台車・振子ジョイントのインデックスを解決する。"""
    name_to_index: dict[str, int] = {}
    for joint_index in range(p.getNumJoints(robot_id)):
        info = p.getJointInfo(robot_id, joint_index)
        name_to_index[info[1].decode("utf-8")] = joint_index

    missing = [n for n in (CART_JOINT_NAME, POLE_JOINT_NAME) if n not in name_to_index]
    if missing:
        raise RuntimeError(f"必要な関節が URDF に見つかりません: {missing}")

    return name_to_index[CART_JOINT_NAME], name_to_index[POLE_JOINT_NAME]


def disable_default_motors(robot_id: int, cart_joint: int, pole_joint: int) -> None:
    """台車・振子ジョイントの初期速度0モーターを無効化する（force=0）。"""
    for joint_index in (cart_joint, pole_joint):
        p.setJointMotorControl2(
            bodyUniqueId=robot_id,
            jointIndex=joint_index,
            controlMode=p.VELOCITY_CONTROL,
            targetVelocity=0.0,
            force=0.0,
        )


def compute_cart_force(
    pid: PIDController,
    cart_pos: float,
    cart_vel: float,
    pole_angle: float,
    pole_vel: float,
    dt: float,
) -> float:
    """振子角度 PID と台車位置フィードバックから台車の駆動力を算出する。"""
    # 台車が +X 側へ流れたら target_angle を -側へずらし、振子を -X 側へ傾けて
    # 台車が中央（x=0）へ戻るように誘導する
    target_angle = -clamp(
        KP_CART_POS * cart_pos + KD_CART_VEL * cart_vel,
        -MAX_TARGET_ANGLE_OFFSET,
        MAX_TARGET_ANGLE_OFFSET,
    )
    error = pole_angle - target_angle
    raw_force = pid.update(error=error, derivative=pole_vel, dt=dt)
    return clamp(raw_force, -MAX_CART_FORCE, MAX_CART_FORCE)


def run_simulation(
    gui: bool = True,
    duration: float = DURATION_SECONDS,
    initial_angle: float = INITIAL_POLE_ANGLE,
    disturbance_start: float = DISTURBANCE_START,
    disturbance_duration: float = DISTURBANCE_DURATION,
    disturbance_force: float = DISTURBANCE_FORCE,
) -> list[tuple[float, float, float, float]]:
    """シミュレーションを実行し、(t, cart_pos, pole_angle, applied_force) の履歴を返す。"""
    connection_mode = p.GUI if gui else p.DIRECT
    physics_client = p.connect(connection_mode)
    history: list[tuple[float, float, float, float]] = []
    try:
        if gui:
            p.resetDebugVisualizerCamera(
                cameraDistance=3.0,
                cameraYaw=0.0,
                cameraPitch=-10.0,
                cameraTargetPosition=[0.0, 0.0, 1.0],
            )
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, GRAVITY_Z)
        p.setTimeStep(TIME_STEP)

        robot_id = p.loadURDF("cartpole.urdf")
        cart_joint, pole_joint = resolve_joints(robot_id)
        disable_default_motors(robot_id, cart_joint, pole_joint)
        p.resetJointState(robot_id, cart_joint, targetValue=0.0, targetVelocity=0.0)
        p.resetJointState(
            robot_id, pole_joint, targetValue=initial_angle, targetVelocity=0.0
        )

        pid = PIDController(KP_ANGLE, KI_ANGLE, KD_ANGLE)
        total_steps = int(duration / TIME_STEP)
        disturbance_applied = False

        if gui:
            print(
                f"倒立振子 PID 制御開始（初期傾き={initial_angle:.2f} rad, "
                f"外乱={disturbance_start:.1f}s に {disturbance_force:.1f} N）。"
                "ESC / q で終了。"
            )

        step = 0
        while p.isConnected(physics_client) and (gui or step < total_steps):
            try:
                if gui:
                    events = p.getKeyboardEvents()
                    if (KEY_ESC in events and events[KEY_ESC] & p.KEY_WAS_TRIGGERED) or (
                        KEY_Q in events and events[KEY_Q] & p.KEY_WAS_TRIGGERED
                    ):
                        break

                loop_steps = SUBSTEPS if gui else 1
                for _ in range(loop_steps):
                    t = step * TIME_STEP
                    cart_pos, cart_vel = p.getJointState(robot_id, cart_joint)[:2]
                    pole_angle, pole_vel = p.getJointState(robot_id, pole_joint)[:2]

                    force = compute_cart_force(
                        pid, cart_pos, cart_vel, pole_angle, pole_vel, TIME_STEP
                    )
                    if disturbance_start <= t < disturbance_start + disturbance_duration:
                        force += disturbance_force
                        if gui and not disturbance_applied:
                            print(f"[外乱] t={t:.2f}s force+={disturbance_force:.1f} N")
                            disturbance_applied = True

                    p.setJointMotorControl2(
                        bodyUniqueId=robot_id,
                        jointIndex=cart_joint,
                        controlMode=p.TORQUE_CONTROL,
                        force=force,
                    )
                    p.stepSimulation()

                    if step % 24 == 0:  # 10Hz で記録（0.1 秒間隔）
                        history.append((t, cart_pos, pole_angle, force))
                    step += 1

                if gui:
                    time.sleep(LOOP_INTERVAL)
            except p.error:
                if not p.isConnected(physics_client):
                    break
                raise
    except KeyboardInterrupt:
        pass
    finally:
        if p.isConnected(physics_client):
            p.disconnect(physics_client)

    return history


def main() -> None:
    """GUI モードで倒立振子 PID 制御を実行する。"""
    run_simulation(gui=True)


if __name__ == "__main__":
    main()
