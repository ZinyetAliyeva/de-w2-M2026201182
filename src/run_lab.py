"""Generate auditable evidence, run both engines, and verify exact equality."""
import argparse
import json
import statistics
import subprocess
import sys
from pathlib import Path
from time import perf_counter
import pandas as pd
from src.profile_data import read_raw, profile
from src.clean_pandas import cleaning, pivot
from src.clean_polars import lazy_pipeline
from src.analytics import analytics

ID="2026201182"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--outlier-limit",type=float,default=1000)
    ap.add_argument("--drop-outliers",action="store_true")
    args=ap.parse_args()
    orders=Path(f"orders_{ID}.csv")
    customers=Path(f"customers_{ID}.jsonl")
    if not orders.exists() or not customers.exists():
        subprocess.run([sys.executable,"gen_w2.py",ID],check=True)
    Path("evidence").mkdir(exist_ok=True)
    raw_o,raw_c=read_raw(orders,customers)
    profile(raw_o,raw_c)
    kw=dict(outlier_limit=args.outlier_limit,drop_outliers=args.drop_outliers)
    joined,customer,journal,stats=cleaning(orders,customers,**kw)
    table,result=analytics(joined)
    journal.to_csv("cleaning_log.csv",index=False)
    table.to_csv("evidence/city_month_cents.csv")
    # Independent raw indicators and same-key check, with counts before cleaning.
    quality={
        "completeness_raw_missing_order_amount":int(pd.to_numeric(raw_o.amount,errors="coerce").isna().sum()),
        "completeness_raw_missing_customer_email":int(raw_c.email.isna().sum()),
        "uniqueness_raw_order_duplicates":int(raw_o.duplicated().sum()),
        "uniqueness_raw_customer_duplicates":int(raw_c.duplicated().sum()),
        "validity_raw_negative_amount":int((pd.to_numeric(raw_o.amount,errors="coerce")<0).sum()),
        "consistency_raw_noncanonical_status":int((raw_o.status!=raw_o.status.str.lower()).sum()),
        "timeliness_raw_outside_2026":int((pd.to_datetime(raw_o.order_date,format="%d.%m.%Y",errors="coerce").dt.year!=2026).sum()),
        "accuracy_raw_above_threshold_suspect":int((pd.to_numeric(raw_o.amount,errors="coerce")>args.outlier_limit).sum())
    }
    # Quantify the effect of an actual duplicate customer row on completed revenue.
    dup=raw_c[raw_c.customer_id.duplicated(keep=False)]
    affected=joined[(joined.status=="completed") & joined.customer_id.isin(dup.customer_id)]
    result["duplicate_customer_extra_completed_cents_if_joined_raw"]=int(affected.cents.sum())
    pandas_times=[]; polars_times=[]
    for _ in range(3):
        t=perf_counter(); p=pivot(cleaning(orders,customers,**kw)[0]); pandas_times.append(perf_counter()-t)
        t=perf_counter(); q=lazy_pipeline(orders,customers,**kw).collect().to_pandas().set_index("city").sort_index(); polars_times.append(perf_counter()-t)
        q.columns.name=p.columns.name
        pd.testing.assert_frame_equal(p,q,check_dtype=False)
    pd.testing.assert_frame_equal(table,p)
    plan=lazy_pipeline(orders,customers,**kw).explain(optimized=True)
    Path("evidence/polars_plan.txt").write_text(plan+"\n",encoding="utf-8")
    data={"student_id":"M"+ID,"cleaning":stats,"quality_raw":quality,"analysis":result,
          "benchmark":{"pandas_trials_s":pandas_times,"polars_trials_s":polars_times,
                       "pandas_mean_s":statistics.mean(pandas_times),"polars_mean_s":statistics.mean(polars_times),"equal":True},
          "policy":{"outlier_limit":args.outlier_limit,"drop_outliers":args.drop_outliers}}
    Path("evidence/metrics.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("=== CLEANING LOG ===\n",journal.to_string(index=False))
    print("=== PIVOT (cents) ===\n",table.to_string())
    print("=== METRICS ===\n",json.dumps(data,ensure_ascii=False,indent=2))
    print("=== POLARS PLAN ===\n",plan)
    print("PASS: pandas and Polars equality, all 3 trials")

if __name__=="__main__":
    main()
