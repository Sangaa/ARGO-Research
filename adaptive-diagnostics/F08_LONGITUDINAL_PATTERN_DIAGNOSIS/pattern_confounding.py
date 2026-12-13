ROWS = []


def add(n, night, dark_mode, high_load):
    for _ in range(n):
        # Ground-truth generator for this toy:
        # failure is caused only by HIGH_LOAD.
        failure = high_load

        ROWS.append({
            "night":night,
            "dark_mode":dark_mode,
            "high_load":high_load,
            "failure":failure,
        })


# Night: dark mode and high load are both common.
add(75,1,1,1)
add(15,1,1,0)
add(5,1,0,1)
add(5,1,0,0)

# Day: both are less common.
add(5,0,1,1)
add(5,0,1,0)
add(15,0,0,1)
add(75,0,0,0)


def failure_rate(feature, value, condition=None):
    subset = [
        row for row in ROWS
        if row[feature] == value
        and (condition is None or condition(row))
    ]

    failures = sum(row["failure"] for row in subset)
    return len(subset),failures / len(subset)


for feature in ["dark_mode","high_load","night"]:
    print(
        feature,
        "present=",failure_rate(feature,1),
        "absent=",failure_rate(feature,0),
    )

print(
    "WITHIN_HIGH_LOAD",
    "dark=",failure_rate("dark_mode",1,lambda r:r["high_load"]==1),
    "not_dark=",failure_rate("dark_mode",0,lambda r:r["high_load"]==1),
)

print(
    "WITHIN_LOW_LOAD",
    "dark=",failure_rate("dark_mode",1,lambda r:r["high_load"]==0),
    "not_dark=",failure_rate("dark_mode",0,lambda r:r["high_load"]==0),
)
