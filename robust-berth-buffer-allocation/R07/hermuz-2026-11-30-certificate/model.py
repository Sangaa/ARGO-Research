import heapq

CORPUS = (
    ("single", (2,), (1,), 9),
    ("same_tick", (0, 0, 0), (1, 1, 1), 1),
    ("strict", (0, 0, 0), (1, 1, 1), 10),
    ("staggered", (0, 10, 20), (1, 1, 1), 10),
    ("unordered", (4, 0, 3, 1), (1, 1, 2, 1), 8),
    ("six", (2, 0, 2, 1, 4, 0), (1,)*6, 10),
    ("seven", (3, 0, 6, 2, 6, 1, 5), (2, 1, 1, 2, 1, 1, 1), 10),
)

def run(arrivals, durations, opening, capacity):
    calendar = [(t, "arrival", i) for i, t in enumerate(arrivals)]
    heapq.heapify(calendar)
    heapq.heappush(calendar, (opening, "wake", -1))
    ready, holding, trace = set(), set(), []
    berth = None
    completed = False
    next_start = next_entry = 0
    channel_available = opening

    def record(event, vessel):
        trace.append((now, event, vessel + 1))

    while calendar and next_entry < len(arrivals):
        now = calendar[0][0]
        while calendar and calendar[0][0] == now:
            _, event, vessel = heapq.heappop(calendar)
            if event == "arrival":
                ready.add(vessel)
                record(event, vessel)
            elif event == "completion":
                completed = True
                record(event, vessel)

        if now >= channel_available:
            entered = True
            if next_entry in holding:
                holding.remove(next_entry)
                record("entry", next_entry)
            elif next_entry == berth and completed:
                record("entry", berth)
                record("release", berth)
                berth = None
                completed = False
            else:
                entered = False
            if entered:
                next_entry += 1
                channel_available = now + 1
                heapq.heappush(calendar, (channel_available, "wake", -1))

        if completed and len(holding) < capacity:
            holding.add(berth)
            record("release", berth)
            berth = None
            completed = False

        if berth is None and next_start in ready:
            berth = next_start
            next_start += 1
            record("start", berth)
            heapq.heappush(calendar, (now + durations[berth], "completion", berth))

    assert next_entry == len(arrivals)
    return trace
