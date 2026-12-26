import json
from pathlib import Path


def landing(*, name, left, right, y, depth):
    return [
        dict(name=name + suffix, type="line", points=[[left + inset, row], [right - inset, row]],
             color=color, width=2)
        for suffix, row, inset, color in [
            ("_front", y, 0, "#E95044"),
            ("_back", y - depth, 2, "#37B9CF"),
        ]
    ]


def rail_junctions(*, positions):
    return dict(name="landing_rail_junctions", type="dot", points=positions,
                color="#A865D8", width=5)


marks = landing(name="upper_landing", left=723, right=879, y=602, depth=5)
marks += landing(name="lower_landing", left=711, right=891, y=647, depth=7)
marks.append(rail_junctions(positions=[[718, 599], [883, 599], [704, 643], [897, 643]]))
Path(__file__).with_name("marks.json").write_text(json.dumps(marks, indent=2), encoding="utf-8")
