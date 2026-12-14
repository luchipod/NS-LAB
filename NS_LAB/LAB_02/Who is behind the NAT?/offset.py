import pandas as pd

FILE = "es-2_NS.csv"
RATE = 1000 #tick tcp
T_POST = 447.288498 #frame.time_relative admin
TS_POST = 1711358341 #TSval admin
TOL = 100 #tolleranza

#lettura
if FILE.endswith(".xlsx"):
    df = pd.read_excel(FILE)
else:
    df = pd.read_csv(FILE)

offset_admin = TS_POST - RATE * T_POST
df["diff"] = df["Timestamp value"] - RATE * df["Time"] - offset_admin #differenza di ogni SYN rispetto al riferimento
admin = df[df["diff"].abs() < TOL].sort_values("Time") #solo gli stream vicini al clock admin

print(f"offset admin: {offset_admin:.1f}")
print(f"SYN totali: {len(df)}, stream admin: {len(admin)}")
print(admin[["Stream index", "Time", "Timestamp value", "diff"]].round(1).to_string(index=False))

streams = sorted(admin["Stream index"].unique())
print("\nStream admin:", streams)
print("Filtro Wireshark:\ntcp.stream in {" + ",".join(map(str, streams)) + "}")