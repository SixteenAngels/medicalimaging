"""Research predictive entropy and explicit abstention."""
import math

def assess(scores, max_entropy, min_confidence):
    p=list(map(float,scores))
    if len(p)<2 or any(not math.isfinite(x) or x<0 or x>1 for x in p) or not math.isclose(sum(p),1,abs_tol=1e-5):raise ValueError("Categorical probabilities required")
    if not 0<=max_entropy<=1 or not 0<=min_confidence<=1:raise ValueError("Invalid thresholds")
    entropy=-sum(x*math.log(x) for x in p if x)/math.log(len(p))
    return {"normalized_entropy":entropy,"max_probability":max(p),"abstain":entropy>max_entropy or max(p)<min_confidence,"ood_validated":False}
