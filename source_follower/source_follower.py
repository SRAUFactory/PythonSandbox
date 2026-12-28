"""MOSFET ソースフォロワ回路の過渡解析シミュレーション (PySpice)

参考記事:
    https://qiita.com/yoshiasa1117/items/bceac0727e6670900876
    （※環境ポリシーにより記事本文の直接取得ができなかったため、
      一般的な NMOS ソースフォロワ回路構成・パラメータで実装しています。）

実行方法:
    ./venv/bin/python source_follower/source_follower.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from PySpice.Spice.Netlist import Circuit
from PySpice.Unit import u_V, u_kHz, u_kOhm, u_ms, u_us


def build_source_follower_circuit() -> Circuit:
    """NMOS ソースフォロワ回路のネットリストを構築する。"""
    circuit = Circuit("NMOS Source Follower")

    # 電源電圧 (VDD = 5.0 V)
    circuit.V("dd", "vdd", circuit.gnd, 5.0 @ u_V)

    # 入力信号源 (DC バイアス 2.5 V + 振幅 0.5 V / 1 kHz 正弦波)
    # dc_offset を offset と一致させて ngspice-47 の stderr 通知を抑止する
    circuit.SinusoidalVoltageSource(
        "in",
        "vin",
        circuit.gnd,
        dc_offset=2.5 @ u_V,
        offset=2.5 @ u_V,
        amplitude=0.5 @ u_V,
        frequency=1.0 @ u_kHz,
    )

    # NMOS モデル定義 (Level 1 簡易モデル)
    # VTO: しきい値電圧, KP: トランスコンダクタンスパラメータ, LAMBDA: チャネル長変調係数
    circuit.model(
        "NMOS_MODEL",
        "NMOS",
        level=1,
        vto=1.0,
        kp=2.0e-3,
        lambda_=0.02,
    )

    # NMOS トランジスタ (ドレイン: vdd, ゲート: vin, ソース: vout, バルク: gnd)
    circuit.MOSFET(1, "vdd", "vin", "vout", circuit.gnd, model="NMOS_MODEL")

    # ソース抵抗 (Rs = 1 kΩ)
    circuit.R("s", "vout", circuit.gnd, 1.0 @ u_kOhm)

    return circuit


def run_simulation(circuit: Circuit):
    """過渡解析を実行し、時間・入力電圧・出力電圧を返す。"""
    simulator = circuit.simulator(temperature=25, nominal_temperature=25)
    analysis = simulator.transient(step_time=10 @ u_us, end_time=5 @ u_ms)

    time_ms = np.array(analysis.time) * 1e3
    vin = np.array(analysis["vin"])
    vout = np.array(analysis["vout"])
    return time_ms, vin, vout


def save_waveform_plot(
    time_ms: np.ndarray,
    vin: np.ndarray,
    vout: np.ndarray,
    output_path: Path,
) -> None:
    """入力波形・出力波形をグラフに描画して保存する。"""
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    ax.plot(time_ms, vin, label="Input (Vin)", color="#1f77b4", linewidth=2.0)
    ax.plot(time_ms, vout, label="Output (Vout)", color="#ff7f0e", linewidth=2.0, linestyle="--")

    ax.set_title("NMOS Source Follower - Transient Analysis")
    ax.set_xlabel("Time [ms]")
    ax.set_ylabel("Voltage [V]")
    ax.set_xlim(time_ms[0], time_ms[-1])
    ax.grid(True, linestyle=":", alpha=0.7)
    ax.legend(loc="upper right")

    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def main() -> None:
    circuit = build_source_follower_circuit()
    time_ms, vin, vout = run_simulation(circuit)

    # 波形統計の算出・表示
    vin_pp = float(np.ptp(vin))
    vout_pp = float(np.ptp(vout))
    gain = vout_pp / vin_pp if vin_pp > 0 else 0.0
    dc_shift = float(np.mean(vin - vout))

    print("=== NMOS Source Follower Transient Analysis ===")
    print(f"Vin : min={vin.min():.3f} V, max={vin.max():.3f} V, Vpp={vin_pp:.3f} V")
    print(f"Vout: min={vout.min():.3f} V, max={vout.max():.3f} V, Vpp={vout_pp:.3f} V")
    print(f"Voltage Gain (Vout_pp / Vin_pp): {gain:.3f}")
    print(f"Mean DC Offset (Vin - Vout)    : {dc_shift:.3f} V")

    output_path = Path(__file__).resolve().parent / "output_waveform.png"
    save_waveform_plot(time_ms, vin, vout, output_path)
    print(f"Saved waveform graph to: {output_path}")


if __name__ == "__main__":
    main()
