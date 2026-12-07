"""Geometry shared by the animation and its mathematical checks."""
import numpy as np


def koch_step(points):
    """Replace each edge of a counterclockwise polygon by an outward bump."""
    result = []
    for a, b in zip(points, np.roll(points, -1, axis=0)):
        v = (b - a) / 3
        outward = np.array([v[1], -v[0], 0.0])
        result.extend([a, a + v, a + 1.5 * v + np.sqrt(3) / 2 * outward, a + 2 * v])
    return np.array(result)


def koch_polygon(stage):
    angles = np.array([np.pi / 2, 7 * np.pi / 6, 11 * np.pi / 6])
    points = np.column_stack([2 * np.cos(angles), 2 * np.sin(angles), np.zeros(3)])
    for _ in range(stage):
        points = koch_step(points)
    return points


CENTER = np.array([0.0, -0.15, 0.0])


def radius(t):
    return 1.75 * (1 + 0.13 * np.sin(3 * t) + 0.07 * np.cos(5 * t))


def curve_point(t, scale=1.0):
    return CENTER + scale * radius(t) * np.array([np.cos(t), np.sin(t), 0.0])


def curve_points(start=0, end=2 * np.pi, count=321):
    return np.array([curve_point(t) for t in np.linspace(start, end, count)])


def boundary_example(half_span, neighborhood_radius):
    x_angle = 0.65
    crossing_angle = x_angle - 0.4 * half_span
    parameters = np.linspace(0, 1, 181)
    crossing_t = (1 - .32) / (1.50 - .32)
    angles = crossing_angle + .30 * np.sin(np.pi * (parameters - crossing_t))
    route = np.array([curve_point(a, .32 + 1.18*t) for a,t in zip(angles,parameters)])
    return {
        "route": route,
        "x": curve_point(x_angle),
        "y": curve_point(crossing_angle),
        "a": curve_point(crossing_angle, 0.32),
        "b": curve_point(crossing_angle, 1.50),
        "short": curve_points(x_angle - half_span, x_angle + half_span, 81),
        "long": curve_points(x_angle + half_span, x_angle - half_span + 2 * np.pi),
        "radius": neighborhood_radius,
    }


def sphere_loop(s, theta):
    """Contract an equator on S² while fixing (1, 0, 0)."""
    a = np.pi * s / 2
    n = np.array([np.sin(a), 0, np.cos(a)])
    u = np.array([np.cos(a), 0, -np.sin(a)])
    return np.sin(a) * n + np.cos(a) * (np.cos(theta) * u + np.sin(theta) * np.array([0, 1, 0]))


def project3(points):
    """Orthographic camera: a sphere stays round; vertical points point upward."""
    p = np.asarray(points)
    right = np.array([np.sqrt(3)/2, -0.5, 0])
    up = np.array([0.25, np.sqrt(3)/4, np.sqrt(3)/2])
    return np.stack([p @ right, p @ up, np.zeros(p.shape[:-1])], axis=-1)


def stereographic(p):
    p = np.asarray(p)
    if np.any(np.isclose(p[..., 2], 1)):
        raise ValueError('The north pole is omitted.')
    return np.stack([p[..., 0]/(1-p[..., 2]), p[..., 1]/(1-p[..., 2]), np.zeros(p.shape[:-1])], axis=-1)


def retract(p, s):
    p = np.asarray(p)
    norm = np.linalg.norm(p, axis=-1, keepdims=True)
    if np.any(norm == 0):
        raise ValueError('The origin is omitted.')
    return (1-s)*p + s*p/norm


def winding(points, observer):
    """Net argument change for a closed sampled curve avoiding the observer."""
    delta = np.asarray(points) - observer
    if np.any(np.linalg.norm(delta[:, :2], axis=1) < 1e-9):
        raise ValueError('The observer cannot lie on the curve.')
    angles = np.unwrap(np.arctan2(delta[:, 1], delta[:, 0]))
    return (angles[-1] - angles[0]) / (2*np.pi)


def jagged_polygon():
    """Ordered polar vertices give an irregular polygon without crossings."""
    rng = np.random.default_rng(409)
    angles = np.linspace(0, 2*np.pi, 42, endpoint=False) + rng.uniform(-.045, .045, 42)
    radii = rng.uniform(.8, 2.5, 42)
    return np.column_stack([1.25*radii*np.cos(angles), radii*np.sin(angles), np.zeros(42)])


def osgood_polygon(stage, level=0):
    """Lance–Thomas construction in Nasso and Volčič §5, closed outside the square."""
    def arc(depth, k):
        if depth == 0:
            return np.array([[0., 0.], [1., 1.]])
        child = arc(depth-1, k+1)
        side = (1-1/(k+3)**2)/2
        return np.vstack([side*child + offset for offset in
                          ([0,0], [0,1-side], [1-side,0], [1-side,1-side])])
    points = np.vstack([arc(stage, level), [1.15, 1.15], [1.15, -.15], [-.15, -.15]])
    return np.column_stack([points, np.zeros(len(points))])


def inverse_stereographic(points):
    p = np.asarray(points)
    square = np.sum(p[..., :2]**2, axis=-1)
    return np.stack([2*p[...,0]/(1+square), 2*p[...,1]/(1+square),
                     (square-1)/(1+square)], axis=-1)
