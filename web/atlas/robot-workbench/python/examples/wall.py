async def main(robot):
    # Aim straight at a broad stationary wall. Use a level floor and mark the start.
    demand = 25
    points = await robot.wall_trace(demand, 1000)
    r0 = points[0]["range_mm"]
    motion = []
    for point in points:
        r = point["range_mm"]
        await robot.log({**point, "travel_toward_wall_mm": None if r is None else r0-r,
                         "wheel_demand_pct": demand if point["phase"]=="driving" else 0})
        if point["phase"] == "driving" and r is not None:
            motion.append((point["time_ms"]/1000, r))
    if len(motion) >= 3:
        t0 = sum(t for t, _ in motion)/len(motion)
        mean_r = sum(r for _, r in motion)/len(motion)
        slope = sum((t-t0)*(r-mean_r) for t,r in motion)/sum((t-t0)**2 for t,_ in motion)
        await robot.log({"driving_samples":len(motion), "mean_approach_mm_s":round(-slope,1)})
