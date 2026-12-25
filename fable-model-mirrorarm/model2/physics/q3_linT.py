# -*- coding: utf-8 -*-
"""Q3 with collisions among the electrons whose rate grows as a power of their temperature: t_ee = 0.083 ps (353 K / T_e)^p, T_e the local temperature of the gas (p = 1: the measured law, Zeng and others 2024).
Uses kin_ft.Arm unchanged; only the collision time is set from the temperature at every step.
usage: python q3_linT.py <p> <label suffix> <job> ...   ; job as in q3_batch.py: arm:factor:friction:cooling times:clocks     written into q3_ft.json under "p<p> <job>" """
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_ft as kf
import q3_ft


class ArmT(kf.Arm):
    power = 1.0
    tee0 = kf.ka.TEE

    def drift(self, n, Pi, e):
        b, T, z = super().drift(n, Pi, e)
        self.tee = self.tee0 * (self.th0 / T) ** self.power
        return b, T, z


if __name__ == "__main__":
    ArmT.power = float(sys.argv[1])
    kf.Arm = ArmT
    print("collision time 0.083 ps x (353 K / T_e)^%.1f, local" % ArmT.power, flush=True)
    for j in sys.argv[2:]:
        arm, s, tau, tcs, clocks = j.split(":")[:5]
        q3_ft.main("p%.1f %s" % (ArmT.power, j), float(s), float(tau), [float(c) for c in tcs.split(",")], clocks.split(","), arm=arm)
