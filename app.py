from flask import Flask,request,jsonify,send_from_directory
from flask_cors import CORS
import sqlite3,os,math,time
import numpy as np
try:
 from sklearn.ensemble import IsolationForest
 SK=True
except: SK=False

BASE=os.path.dirname(os.path.abspath(__file__)); DB=os.path.join(BASE,"maintenance.db")
FRONT=os.path.join(os.path.dirname(BASE),"frontend")
app=Flask(__name__,static_folder=FRONT,static_url_path=""); CORS(app)
model=None; baseline=None

def conn():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init():
 c=conn()
 c.execute("CREATE TABLE IF NOT EXISTS readings(id INTEGER PRIMARY KEY,ts REAL,ax REAL,ay REAL,az REAL,rms REAL,mag REAL)")
 c.execute("CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,ts REAL,condition TEXT,confidence REAL,reason TEXT)")
 c.commit(); c.close()
def rows(n=100):
 c=conn(); r=c.execute("SELECT ax,ay,az,rms,mag FROM readings ORDER BY id DESC LIMIT ?",(n,)).fetchall(); c.close(); return list(reversed(r))
def feat(r):
 if not r:return None
 ax=np.array([x["ax"] for x in r]); ay=np.array([x["ay"] for x in r]); az=np.array([x["az"] for x in r]); m=np.array([x["mag"] for x in r])
 return {"mean":float(m.mean()),"std":float(m.std()),"rms":float(np.sqrt(np.mean(m*m))),"ptp":float(np.ptp(m)),
         "rx":float(np.sqrt(np.mean(ax*ax))),"ry":float(np.sqrt(np.mean(ay*ay))),"rz":float(np.sqrt(np.mean(az*az)))}
def calibrate_model():
 global model,baseline
 r=rows(1000)
 if len(r)<50:return False
 X=[]
 for i in range(0,len(r)-24,10):
  f=feat(r[i:i+25]); X.append([f["mean"],f["std"],f["rms"],f["ptp"],f["rx"],f["ry"],f["rz"]])
 X=np.array(X); baseline={"mean":X.mean(0),"std":np.maximum(X.std(0),1e-6),"rms":float(X[:,2].mean())}
 model=IsolationForest(n_estimators=120,contamination=.1,random_state=42).fit(X) if SK and len(X)>=10 else None
 return True
def classify(f):
 if baseline is None:return "CALIBRATE",0,"Collect normal readings, then calibrate."
 x=np.array([f["mean"],f["std"],f["rms"],f["ptp"],f["rx"],f["ry"],f["rz"]])
 z=float(np.mean(np.abs((x-baseline["mean"])/baseline["std"])))
 ratio=f["rms"]/max(baseline["rms"],1e-6)
 an=0
 if model is not None: an=max(0,min(1,.5-float(model.decision_function([x])[0])))
 score=max(z/4,(ratio-1)/1.5,an)
 if ratio>=1.7 or z>=3 or an>=.82: return "FAULT",round(min(99,60+35*score),1),f"Vibration substantially above baseline (RMS ratio {ratio:.2f})."
 if ratio>=1.3 or z>=1.8 or an>=.55: return "WARNING",round(min(99,60+35*score),1),f"Vibration elevated versus baseline (RMS ratio {ratio:.2f})."
 return "NORMAL",round(min(99,60+35*score),1),f"Vibration within learned baseline (RMS ratio {ratio:.2f})."

@app.get("/")
def home():return send_from_directory(FRONT,"index.html")
@app.post("/api/sensor")
def sensor():
 d=request.get_json(silent=True) or {}
 try: ax,ay,az=map(float,(d["ax"],d["ay"],d["az"]))
 except:return jsonify(error="Expected numeric ax, ay, az"),400
 mag=math.sqrt(ax*ax+ay*ay+az*az); rr=rows(99)+[{"ax":ax,"ay":ay,"az":az,"mag":mag}]
 rms=math.sqrt(sum(x["mag"]**2 for x in rr)/len(rr)); now=time.time()
 c=conn(); c.execute("INSERT INTO readings(ts,ax,ay,az,rms,mag) VALUES(?,?,?,?,?,?)",(now,ax,ay,az,rms,mag)); c.commit(); c.close()
 f=feat(rows(100)); condition,conf,reason=classify(f)
 if condition in ("WARNING","FAULT"):
  c=conn(); c.execute("INSERT INTO events(ts,condition,confidence,reason) VALUES(?,?,?,?)",(now,condition,conf,reason)); c.commit(); c.close()
 return jsonify(ok=True,timestamp=now,ax=ax,ay=ay,az=az,rms=rms,condition=condition,confidence=conf,reason=reason)

@app.get("/api/status")
def status():
 r=rows(100)
 if not r:return jsonify(device="ESP32-C3 SuperMini",sensor="MPU6050",connection="WAITING",condition="WAITING",confidence=0,calibrated=baseline is not None,samples=0)
 f=feat(r); co,cf,re=classify(f); x=r[-1]
 return jsonify(device="ESP32-C3 SuperMini",sensor="MPU6050",connection="ONLINE",ax=x["ax"],ay=x["ay"],az=x["az"],rms=f["rms"],condition=co,confidence=cf,reason=re,calibrated=baseline is not None,samples=len(r))
@app.get("/api/history")
def history():
 c=conn(); r=c.execute("SELECT ts,ax,ay,az,rms FROM readings ORDER BY id DESC LIMIT 300").fetchall(); c.close(); return jsonify([dict(x) for x in reversed(r)])
@app.post("/api/calibrate")
def cal():
 ok=calibrate_model(); return jsonify(ok=ok,calibrated=baseline is not None,message="Normal baseline learned." if ok else "Need at least 50 readings first.")
@app.post("/api/reset")
def reset():
 global model,baseline
 model=None; baseline=None; c=conn(); c.execute("DELETE FROM readings"); c.execute("DELETE FROM events"); c.commit(); c.close(); return jsonify(ok=True)
init()
if __name__=="__main__":app.run(host="0.0.0.0",port=5000,debug=False)
