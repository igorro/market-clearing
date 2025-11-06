
''' 
Simple Market Clearing Model

Author: Igor Kwiecinski, Nov 2025
'''

# Import packages

from pulp import * 
from itertools import accumulate as cum
import matplotlib.pyplot as plt


# Import data

generators = []
with open("generators_data.txt", "r") as f:
    for line in f:
        name, bid_id, q_max, bid = line.split()
        generators.append({
            "name": name,
            "bid_id": bid_id,
            "q_max": float(q_max),
            "bid": float(bid) 
            })

consumers = []
with open("consumers_data.txt", "r") as f:
    for line in f:
        name, bid_id, q_max, bid = line.split()
        consumers.append({
            "name": name,
            "bid_id": bid_id,
            "q_max": float(q_max),
            "bid": float(bid)
        })

gen_ids = [g["bid_id"] for g in generators]
con_ids = [c["bid_id"] for c in consumers]


# Decision variables

D = LpVariable.dicts("D", con_ids, 0, cat="Continuous")
S = LpVariable.dicts("S", gen_ids, 0, cat="Continuous")

# Problem

prob = LpProblem("Market_clearing", LpMaximize)


# Objective function

prob += lpSum(D[c["bid_id"]]*c["bid"] for c in consumers) - \
        lpSum(S[g["bid_id"]]*g["bid"] for g in generators), \
        "Total social welfare"


# Constraints

prob += lpSum(D[c["bid_id"]] for c in consumers) - \
        lpSum(S[g["bid_id"]] for g in generators) == 0, \
        "Market_Balance"

for c in consumers:
    prob += D[c["bid_id"]] <= c["q_max"], f"DemandCap_{c["bid_id"]}"

for g in generators:
    prob += S[g["bid_id"]] <= g["q_max"], f"SupplyCap_{g["bid_id"]}"


# Solve

prob.solve()


# Results

print("Status: ", LpStatus[prob.status])

for v in prob.variables():
    print(v.name, " = ", v.varValue)

mcp = prob.constraints["Market_Balance"].pi
print("Market clearing price: ", mcp)


# Plot of market clearing 

generators.sort(key=lambda x : x["bid"])
consumers.sort(key=lambda x : x["bid"], reverse=True)

gen_bids = [g["bid"] for g in generators]
gen_quant = [g["q_max"] for g in generators]

con_bids = [c["bid"] for c in consumers]
con_quant = [c["q_max"] for c in consumers]

cum_gen = list(cum(gen_quant))
cum_con = list(cum(con_quant))

cum_gen_ext  = [0] + cum_gen
gen_bids_ext = gen_bids + [gen_bids[-1]]

cum_con_ext  = [0] + cum_con 
con_bids_ext = con_bids + [con_bids[-1]]

plt.figure(figsize=(8,5))
plt.step(cum_gen_ext,gen_bids_ext, where="post", label="Supply", color="blue")
plt.step(cum_con_ext,con_bids_ext, where="post", label="Demand", color="red")
plt.axhline(y=mcp, color="green", linestyle="--", label=f"MCP = {mcp:.2f}")
plt.xlabel("Quantity (MWh)")
plt.ylabel("Price (€/MWh)")
plt.legend()
plt.grid('minor')
plt.title("Electricity Market Clearing (Merit Order)")
plt.show()  