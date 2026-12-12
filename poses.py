"""Regression for two geometric poses from the independent guided-key review."""
from math import sin, cos
from pathlib import Path
import json
from inspection import inventory, section, drive


def check_pose(folder=Path('builds/exact')):
    placed, _ = inventory(folder, json.loads((folder/'manifest.json').read_text()), False)
    stop, stroke = drive(placed, False)
    # Follow one interior point of the key shoulder in the proposed rigid tilt.
    # The geometry must exclude this exact path. This does not rule out all lift.
    angle = .047
    slide = 1.25
    y = -43
    x0 = stop-stroke
    z0 = 3.8
    rear, front = section(placed['keyB'], y, z0)
    assert rear < x0 < front
    offset = x0 - front
    x = front + slide + offset*cos(angle) + (z0-2.8)*sin(angle)
    z = 2.8 - offset*sin(angle) + (z0-2.8)*cos(angle)
    lo, hi = section(placed['keeperB'], y, z)
    assert lo < x < hi, 'old tilt is no longer excluded'
    tip_z = 2.8 - offset*sin(angle)
    assert tip_z > 5.6
    # A small in-plane yaw can still matter. Compute loss at y=32. No force
    # or probability is assigned to this pose. The 0.10 datum is a bench gate.
    yaw = .009
    v = (32 - 56.30 + 65*sin(yaw))/cos(yaw)
    lag = stop - (248-62*cos(yaw)+v*sin(yaw))
    assert .21 < lag < .212
    print(f'Former tilt intersects keeper at x={x:.3f}, y={y}, z={z:.3f} mm.')
    print(f'Yaw example gives {lag:.3f} mm lag. Verify the loaded face on hardware.')
    return x, y, z


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    check_pose()
