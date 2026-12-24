import heapq
import itertools
import math


def reconstruct_path(came_from, current_key, states):
    path = [states[current_key]]

    while current_key in came_from:
        current_key = came_from[current_key]
        path.append(states[current_key])

    path.reverse()

    return path


def validate_number(value, name):
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError(
            f"{name} must be a finite non-negative number"
        )


def a_star_search(
    initial_state,
    goal_test,
    successors,
    heuristic,
    state_key=None,
    tie_breaker=None,
):
    if not callable(goal_test):
        raise TypeError("goal_test must be callable")

    if not callable(successors):
        raise TypeError("successors must be callable")

    if not callable(heuristic):
        raise TypeError("heuristic must be callable")

    if state_key is None:
        state_key = lambda state: state

    if not callable(state_key):
        raise TypeError("state_key must be callable")

    if tie_breaker is not None and not callable(tie_breaker):
        raise TypeError("tie_breaker must be callable")

    if tie_breaker is None:
        tie_breaker = lambda state: 0

    open_list = []

    counter = itertools.count()

    g_score = {}
    came_from = {}
    states = {}

    start_key = state_key(initial_state)

    try:
        hash(start_key)
    except TypeError as exc:
        raise TypeError(
            "state_key must return a hashable value"
        ) from exc

    start_g = 0

    start_h = heuristic(initial_state)
    validate_number(start_h, "heuristic")

    start_tie = tie_breaker(initial_state)
    validate_number(start_tie, "tie_breaker")

    start_f = start_g + start_h

    g_score[start_key] = start_g
    states[start_key] = initial_state

    heapq.heappush(
        open_list,
        (
            start_f,
            start_tie,
            next(counter),
            start_g,
            start_key,
        )
    )

    while open_list:

        _, _, _, current_g, current_key = heapq.heappop(
            open_list
        )

        if current_g != g_score.get(current_key):
            continue

        current_state = states[current_key]

        if goal_test(current_state):
            path = reconstruct_path(
                came_from,
                current_key,
                states
            )

            return path, current_g

        for next_state, step_cost in successors(current_state):

            validate_number(step_cost, "step_cost")

            next_key = state_key(next_state)

            try:
                hash(next_key)
            except TypeError as exc:
                raise TypeError(
                    "state_key must return a hashable value"
                ) from exc

            tentative_g = current_g + step_cost

            if tentative_g >= g_score.get(next_key, math.inf):
                continue

            next_h = heuristic(next_state)
            validate_number(next_h, "heuristic")

            next_tie = tie_breaker(next_state)
            validate_number(next_tie, "tie_breaker")

            next_f = tentative_g + next_h

            came_from[next_key] = current_key

            g_score[next_key] = tentative_g
            states[next_key] = next_state

            heapq.heappush(
                open_list,
                (
                    next_f,
                    next_tie,
                    next(counter),
                    tentative_g,
                    next_key,
                )
            )

    return None, math.inf