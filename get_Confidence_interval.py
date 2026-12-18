from scipy.stats import binomtest
import numpy as np

true, n = 196,200
res = binomtest(true, n, p=0.5)
ci = res.proportion_ci(0.95,"wilson")
print(ci.low,ci.high)
