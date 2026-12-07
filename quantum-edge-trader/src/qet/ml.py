"""Optional ML regime classifier. No network calls; trains only on supplied OHLCV history."""
from __future__ import annotations
from statistics import mean, pstdev

def _features(rows, i, window=20):
    chunk=rows[max(0,i-window):i+1]
    closes=[float(x.close) for x in chunk]
    ranges=[float(x.high)-float(x.low) for x in chunk]
    vols=[float(x.tick_volume) for x in chunk]
    momentum=(closes[-1]/closes[0]-1.0) if closes[0] else 0.0
    volatility=(pstdev(closes)/mean(closes)) if len(closes)>1 and mean(closes) else 0.0
    vol_z=((vols[-1]-mean(vols))/pstdev(vols)) if len(vols)>2 and pstdev(vols)>0 else 0.0
    avg_range=mean(ranges) if ranges else 0.0
    return [momentum,volatility,avg_range,vol_z]

def train_regime_model(bars, horizon=4, flat_threshold=0.0005):
    """Returns a fitted sklearn model; requires optional extra [ml]. Labels are trend/up/down/flat."""
    try:
        from sklearn.ensemble import RandomForestClassifier
    except ImportError as exc:
        raise RuntimeError("Install optional ML dependencies: pip install -e '.[ml]'") from exc
    X=[]; y=[]
    for i in range(25,len(bars)-horizon):
        base=float(bars[i].close); future=float(bars[i+horizon].close)
        change=(future/base-1.0) if base else 0.0
        label="flat" if abs(change)<flat_threshold else "up" if change>0 else "down"
        X.append(_features(bars,i)); y.append(label)
    if len(X)<30: raise ValueError("At least 60+ bars are recommended to train a minimally useful model")
    model=RandomForestClassifier(n_estimators=160,max_depth=5,min_samples_leaf=4,
                                 class_weight="balanced",random_state=42)
    model.fit(X,y)
    return model

def predict_regime(model,bars):
    if len(bars)<26: return {"regime":"unknown","confidence":0.0}
    probs=model.predict_proba([_features(bars,len(bars)-1)])[0]
    classes=list(model.classes_); idx=max(range(len(probs)),key=probs.__getitem__)
    return {"regime":classes[idx],"confidence":float(probs[idx])}
