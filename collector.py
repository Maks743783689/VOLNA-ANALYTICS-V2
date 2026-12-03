from datetime import datetime, timezone
from pathlib import Path
import os
import time
import pandas as pd
import requests

API_URL = "https://catalog.api.2gis.com/3.0/items"
HISTORY_COLUMNS = ["collected_at","branch_id","name","address","place_id","rating","review_count","status","source"]
CHANGE_COLUMNS = ["detected_at","branch_id","name","address","field","old_value","new_value","change"]

def load_branches(path):
    path = Path(path)
    if not path.exists():
        return pd.DataFrame(columns=["branch_id","name","address","query","place_id"])
    df = pd.read_csv(path,dtype=str).fillna("")
    for c in ["branch_id","name","address","query","place_id"]:
        if c not in df: df[c] = ""
    return df

def _load_csv(path, columns):
    path = Path(path)
    if not path.exists(): return pd.DataFrame(columns=columns)
    try:
        df = pd.read_csv(path)
        for c in columns:
            if c not in df: df[c] = None
        return df[columns]
    except (pd.errors.EmptyDataError,OSError):
        return pd.DataFrame(columns=columns)

def load_history(path): return _load_csv(path,HISTORY_COLUMNS)
def load_changes(path): return _load_csv(path,CHANGE_COLUMNS)

def _extract_rating(item):
    rev = item.get("reviews") or {}
    rating = rev.get("general_rating") or rev.get("org_rating") or rev.get("rating")
    count = rev.get("general_review_count") or rev.get("org_review_count") or rev.get("review_count") or 0
    try: rating = float(rating) if rating is not None else None
    except (TypeError,ValueError): rating = None
    try: count = int(count)
    except (TypeError,ValueError): count = 0
    return rating,count

def fetch_place(query,key,place_id=""):
    params={"key":key,"locale":"ru_KZ","page_size":10,
            "fields":"items.reviews,items.address,items.full_address_name,items.point"}
    if place_id.strip():
        params["id"]=place_id.strip()
        url="https://catalog.api.2gis.com/3.0/items/byid"
    else:
        params["q"]=query
        url=API_URL
    response=requests.get(url,params=params,timeout=25)
    response.raise_for_status()
    items=(response.json().get("result") or {}).get("items") or []
    return items[0] if items else None

def collect_all(branches,key):
    rows=[]
    timestamp=datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    for _,b in branches.iterrows():
        bid=str(b.get("branch_id","")).strip()
        name=str(b.get("name","")).strip()
        address=str(b.get("address","")).strip()
        query=str(b.get("query","")).strip() or f"{name} {address} Караганда"
        place_id=str(b.get("place_id","")).strip()
        try:
            item=fetch_place(query,key,place_id)
            if item is None:
                rows.append(dict(collected_at=timestamp,branch_id=bid,name=name,address=address,
                    place_id=place_id,rating=None,review_count=0,status="Не найдено в 2ГИС",source="2GIS Places API"))
            else:
                rating,count=_extract_rating(item)
                rows.append(dict(collected_at=timestamp,branch_id=bid,
                    name=name or item.get("name",""),
                    address=item.get("full_address_name") or item.get("address") or address,
                    place_id=str(item.get("id") or place_id),rating=rating,review_count=count,
                    status="OK" if rating is not None else "Нет рейтинга в ответе API",source="2GIS Places API"))
        except requests.RequestException as exc:
            rows.append(dict(collected_at=timestamp,branch_id=bid,name=name,address=address,
                place_id=place_id,rating=None,review_count=0,status=f"Ошибка запроса: {exc}",source="2GIS Places API"))
        time.sleep(0.15)
    return pd.DataFrame(rows,columns=HISTORY_COLUMNS)

def save_history(fresh,history_path,changes_path):
    old=load_history(history_path)
    changes=load_changes(changes_path)
    if fresh.empty: return
    detected_at=datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    events=[]
    if not old.empty:
        old["collected_at"]=pd.to_datetime(old["collected_at"],errors="coerce")
        latest=old.sort_values("collected_at").groupby("branch_id",as_index=False).tail(1).set_index("branch_id")
        for _,new in fresh.iterrows():
            bid=new["branch_id"]
            if bid not in latest.index: continue
            prev=latest.loc[bid]
            for field,label in [("rating","Рейтинг"),("review_count","Количество отзывов")]:
                before,after=prev.get(field),new.get(field)
                if pd.isna(before) or pd.isna(after): continue
                if float(before) != float(after):
                    if field=="rating":
                        delta=float(after)-float(before)
                        change=f"{delta:+.2f}"
                    else:
                        delta=int(after)-int(before)
                        change=f"{delta:+d}"
                    events.append(dict(detected_at=detected_at,branch_id=bid,name=new["name"],
                        address=new["address"],field=label,old_value=before,new_value=after,change=change))
    combined_history=pd.concat([old.drop(columns=[],errors="ignore"),fresh],ignore_index=True)
    combined_changes=pd.concat([changes,pd.DataFrame(events,columns=CHANGE_COLUMNS)],ignore_index=True)
    Path(history_path).parent.mkdir(parents=True,exist_ok=True)
    Path(changes_path).parent.mkdir(parents=True,exist_ok=True)
    combined_history.to_csv(history_path,index=False)
    combined_changes.to_csv(changes_path,index=False)

if __name__=="__main__":
    key=os.getenv("TWOGIS_API_KEY","")
    if not key:
        raise SystemExit("Missing TWOGIS_API_KEY environment variable")
    base=Path(__file__).parent
    branches=load_branches(base/"data"/"branches.csv")
    if branches.empty:
        raise SystemExit("data/branches.csv has no branches")
    fresh=collect_all(branches,key)
    save_history(fresh,base/"data"/"history.csv",base/"data"/"changes.csv")
    print(f"Collected {len(fresh)} branch records.")
