import build123d as bd
from cad import model


def cube_body(size, height, hole_d, hole_inset):
    """A calibration cube with a through-hole at each corner."""
    box = bd.Box(size, size, height)
    offset = size / 2 - hole_inset
    corners = [
        (-offset, -offset), (-offset, offset),
        (offset, -offset), (offset, offset),
    ]
    for x, y in corners:
        cutter = bd.Cylinder(hole_d / 2, height + 2)
        cutter = cutter.translate(bd.Vector(x, y, -1))
        box = box - cutter
    box.label = "calibration_cube"
    box.color = "#4a6fa5"
    return box


@model
def calibration_cube():
    """30 mm square, 30 mm tall, four M3 clearance holes (3.4 mm)."""
    return cube_body(30, 30, 3.4, 5.0)


if __name__ == "__main__":
    calibration_cube()
