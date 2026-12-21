PLACEMENT_POINTS = {
    1: 12,
    2: 9,
    3: 7,
    4: 5,
    5: 4,
    6: 3,
    7: 3,
    8: 2,
    9: 2,
    10: 2,
    11: 1,
    12: 1,
    13: 1,
    14: 1,
    15: 1,
    16: 0,
    17: 0,
    18: 0,
    19: 0,
    20: 0
}

POINTS_PER_KILL = 1


def get_placement_points(placement):

    if type(placement) is not int or placement not in PLACEMENT_POINTS:
        raise ValueError("Placement must be between 1 and 20.")

    return PLACEMENT_POINTS[placement]


def calculate_apex_score(placement, kills):

    if type(kills) is not int or kills < 0:
        raise ValueError("Kills must be a non-negative integer.")

    placement_points = get_placement_points(placement)
    kill_points = kills * POINTS_PER_KILL

    return placement_points + kill_points