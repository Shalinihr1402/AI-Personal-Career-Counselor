import sys
sys.path.insert(0, r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
from pathway_mapper import PathwayMapper

pm = PathwayMapper()
c_elec = pm._find_onet_career("electricians")
print("Career:", c_elec["title"], "| Field:", c_elec.get("field"))
print("Rule:", pm._resolve_career_education_rule(c_elec))
res = pm.get_routes_for_career("electricians", max_routes=20)
print("Total routes:", res["total_routes_found"])
for r in res["routes"]:
    print(" ", r["route_id"], "->", r["starting_pathway_id"])
