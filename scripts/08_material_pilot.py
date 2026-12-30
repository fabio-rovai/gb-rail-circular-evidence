"""Pilot material assessment: four GB rail streams, from public figures only. Every input carries its origin.
E = published evidence, A = our assumption. Run: python3 scripts/08_material_pilot.py"""
import csv, pathlib

ORIGIN = {}
def E(name, value, source): ORIGIN[name] = ("evidence", value, source); return value
def A(name, value, why): ORIGIN[name] = ("assumption", value, why); return value

ARA25 = "Network Rail Annual Report and Accounts 2025"
ARA26 = "Network Rail Annual Report and Accounts 2026"
DB = "Deutsche Bahn Integrated Report 2025, ESRS E5"
DESNZ = "UK Government GHG conversion factors 2026, revised"
EPD = "British Steel rails and sections EPD, 31 July 2026"

# Ballast
blend = E("Blended ballast bought, t (2025/26)", 179354, ARA26)
share = E("Blend as share of ballast bought", 0.18, ARA26)
used = E("Used stone in the blend", 0.50, ARA26)
bought = blend / share
gb_ballast = blend * used / bought
de_ballast = E("Germany: used share of ballast laid (2025)", 0.117, DB)
new_stone = E("New aggregates, kg CO2e per t", 7.80307, DESNZ)
old_stone = E("Closed-loop aggregates, kg CO2e per t", 3.22398, DESNZ)
rail_haul = E("Freight train incl. fuel supply, kg CO2e per t km", 0.02583 + 0.00691, DESNZ)
# Rail
rail = E("Rail delivered, t (2024/25)", 89800, ARA25)
feet = E("Rail reused, feet (2024/25)", 5000, ARA25)
kg_m = A("Rail weight, kg per m", 60, "60E1 section, the heaviest common GB rail; lighter rail lowers the reused tonnage")
gb_rail = feet * 0.3048 * kg_m / 1000 / rail
de_rail = E("Germany: reprofiled rail reused, t (2025)", 4975, DB) / E("Germany: rail steel used, t (2025)", 243000, DB)
new_rail = E("New rail, t CO2e per t, factory gate", 2.94, EPD)
credit = E("End-of-life recycling credit, t CO2e per t", 1.74, EPD)
# Sleepers
slp = E("Sleepers delivered (2024/25)", 375000, ARA25)
de_slp = E("Germany: reconditioned sleepers laid, thousand", 202, DB) / E("Germany: concrete sleepers laid, thousand", 3302, DB)
kg_slp = E("Germany: concrete sleepers, thousand t", 978, DB) / 3302 * 1000
concrete = E("New concrete, kg CO2e per t", 118.80307, DESNZ)
slp_low = kg_slp / 1000 * concrete
slp_high = E("Swedish limit per sleeper with fastenings, kg CO2e", 58, "Trafikverket requirement quoted in Lund thesis, 2026")
# Relays
relays = E("Relays serviced", 737, "Unipart case study"); r_gbp = E("Relay saving, GBP", 600000, "Unipart case study"); r_co2 = E("Relay saving, kg CO2", 1121, "Unipart case study")

per_t = new_stone - old_stone
b_t = max(0, de_ballast - gb_ballast) * bought
r_t = (de_rail - gb_rail) * rail
s_n = de_slp * slp
rows = [
 ["Ballast", f"{bought:,.0f} t bought", f"{gb_ballast:.1%} used stone", f"{de_ballast:.1%}", f"{b_t:,.0f} t", f"{b_t*per_t/1000:,.0f}", f"{b_t*per_t/1000:,.0f}"],
 ["Rail", f"{rail:,} t delivered", f"{gb_rail:.2%} reused", f"{de_rail:.1%}", f"{r_t:,.0f} t", f"{r_t*(new_rail-credit):,.0f}", f"{r_t*new_rail:,.0f}"],
 ["Sleepers", f"{slp:,} delivered", "300,000 reused, destination not stated", f"{de_slp:.1%}", f"{s_n:,.0f} sleepers", f"{s_n*slp_low/1000:,.0f}", f"{s_n*slp_high/1000:,.0f}"],
]
for r in rows: print(r)
print("ballast kg saved per t", round(per_t, 2), "| rail/ballast per tonne", round((new_rail-credit)*1000/per_t), round(new_rail*1000/per_t))
print("rail v ballast at German rates", round(r_t*(new_rail-credit)/(b_t*per_t/1000)), "to", round(r_t*new_rail/(b_t*per_t/1000)))
print("extra km by train that cancels the ballast saving", round(per_t/rail_haul))
print("ceiling if all ballast were blend, t used", round(bought*used), "| now", round(blend*used))
print("ballast bought if 18% is rounded:", round(blend/.185), round(blend/.175))
print("ballast t range:", [round((de_ballast-s*used)*blend/s) for s in (.185,.175)], "CO2 t", [round((de_ballast-s*used)*blend/s*per_t/1000) for s in (.185,.175)])
print("relay GBP", round(r_gbp/relays), "kg", round(r_co2/relays, 2), "| rail reused t", round(feet*.3048*kg_m/1000,1), "| sleeper kg", round(kg_slp), "CO2", round(slp_low,1))
D = pathlib.Path(__file__).parent.parent / "data"
with open(D/"material_pilot_results.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["stream","annual quantity","reuse now","German rate 2025","extra reused at the German rate","t CO2e saved a year, low","t CO2e saved a year, high"]); w.writerows(rows)
with open(D/"material_pilot_inputs.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["input","label","value","source or reason"]); w.writerows([k, *v] for k, v in ORIGIN.items())
