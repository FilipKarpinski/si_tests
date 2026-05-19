from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    key: str
    label: str


CATEGORIES: list[Category] = [
    Category(key="kinesthesis", label="Kinesthesis"),
    Category(key="finger_identification", label="Finger Identification"),
    Category(key="pose_imitation", label="Pose Imitation"),
]
