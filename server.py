"""A local pitch-entry desk. Personal records stay separate from the demo."""
import argparse
import csv
from dataclasses import asdict
from io import StringIO
from pathlib import Path
from threading import Lock
from shots import FIELDS,add_shot,read_shots,wilson
from localweb import ApiError,Response,run

ROOT=Path(__file__).resolve().parent

def distance_band(distance):
    return "0–10 m" if distance<10 else "10–15 m" if distance<15 else "15–20 m" if distance<20 else "20+ m"

def grouped(shots):
    groups={}
    for shot in shots:
        key=(shot.session,shot.drill,shot.foot,distance_band(shot.distance_m))
        item=groups.setdefault(key,{"session":key[0],"drill":key[1],"foot":key[2],"distance_band":key[3],"hits":0,"attempts":0})
        item["hits"]+=shot.on_target;item["attempts"]+=1
    for item in groups.values():
        lo,hi=wilson(item["hits"],item["attempts"])
        item.update(rate=item["hits"]/item["attempts"],lower=lo,upper=hi)
    return sorted(groups.values(),key=lambda r:(r["session"],r["drill"],r["distance_band"],r["foot"]))

def application(data_path):
    lock=Lock()
    def app(method,path,query,payload):
        source=query.get("source",["personal"])[0]
        if source not in ("personal","demo"):raise ApiError("Source must be personal or demo.")
        selected=ROOT/"data/example_shots.csv" if source=="demo" else data_path
        if method=="GET" and path=="/api/health":return {"status":"ok"}
        if method=="GET" and path in ("/api/shots","/api/export"):
            with lock:shots=list(read_shots(selected)) if selected.exists() else []
            if path=="/api/export":
                stream=StringIO(newline="");writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader()
                for shot in shots:
                    row=asdict(shot)
                    row={k:("'"+v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")) else v) for k,v in row.items()}
                    writer.writerow(row)
                return Response(stream.getvalue().encode(),"text/csv; charset=utf-8",
                                headers={"Content-Disposition":"attachment; filename=shot-sessions.csv"})
            return {"source":source,"simulated":source=="demo","shots":[asdict(s) for s in shots],
                    "groups":grouped(shots),"sessions":sorted({s.session for s in shots}),
                    "distance_bands":"Fixed bins: <10, 10–<15, 15–<20, >=20 metres",
                    "interval":"95% Wilson intervals describe binomial sampling uncertainty, not player ability or causal training gains."}
        if method=="POST" and path=="/api/shots":
            if source=="demo":raise ApiError("Switch to My records before recording a personal shot.")
            required={"session","distance_m","foot","on_target","drill","x_m","y_m"}
            if set(payload)!=required:raise ApiError("Send the complete shot entry.")
            if type(payload["on_target"]) is not int or payload["on_target"] not in (0,1):raise ApiError("on_target must be integer 0 or 1.")
            with lock:
                shot=add_shot(data_path,payload["session"],payload["distance_m"],payload["foot"],str(payload["on_target"]),
                              payload["drill"],payload["x_m"],payload["y_m"])
            return {"saved":asdict(shot)}
        raise ApiError("Route not found.",404)
    return app

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--port",type=int,default=8767)
    parser.add_argument("--data",type=Path,default=ROOT/"instance/shots.csv")
    args=parser.parse_args();run(application(args.data),ROOT/"web",args.port)
