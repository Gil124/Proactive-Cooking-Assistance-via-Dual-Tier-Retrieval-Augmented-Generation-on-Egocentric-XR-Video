from functools import cache

from k2_bench.paths import load_config


@cache
def label_map() -> dict:
    return load_config("label_map")


def action_classes() -> list[str]:
    return label_map()["action_classes"]


def entity_states(entity: str) -> list[str]:
    return label_map()["entity_states"][entity]


def map_step_to_action(description: str) -> str:
    return label_map()["captaincook4d_steps"].get(description.strip(), "other")
