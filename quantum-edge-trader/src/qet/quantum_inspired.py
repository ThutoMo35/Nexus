"""Low-cost classical simulated annealing for offline parameter search.

This is NOT quantum computing. It is a deterministic-seed heuristic optimizer intended
for bounded research experiments after a robust walk-forward objective exists.
"""
from __future__ import annotations
import math, random

def simulated_annealing(objective, initial, bounds, iterations=300,
                        temperature=1.0, cooling=0.985, seed=42):
    rng=random.Random(seed)
    current=dict(initial); best=dict(current)
    current_score=float(objective(current)); best_score=current_score
    keys=list(bounds)
    for step in range(max(1,iterations)):
        candidate=dict(current); key=rng.choice(keys)
        low,high=bounds[key]
        span=max(float(high)-float(low),1e-12)
        candidate[key]=min(high,max(low,float(candidate[key])+rng.gauss(0,span*.12)))
        score=float(objective(candidate))
        temp=max(1e-9,temperature*(cooling**step))
        if score>current_score or rng.random()<math.exp(min(0.0,(score-current_score)/temp)):
            current,current_score=candidate,score
        if score>best_score: best,best_score=dict(candidate),score
    return {"parameters":best,"objective":best_score,"method":"classical_simulated_annealing"}
