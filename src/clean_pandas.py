"""Pandas pipeline and analytic pivot."""
import pandas as pd
from src.profile_data import read_raw
from src.rules import MONTHS, OUTLIER_LIMIT
from src.clean_customers import deduplicate, clean_customers
from src.clean_orders import clean_orders
from src.merge_data import merge_orders

def cleaning(orders_path, customers_path, outlier_limit=OUTLIER_LIMIT, drop_outliers=False):
    orders, customers = read_raw(orders_path, customers_path)
    journal=[]
    stats={"initial_orders":len(orders), "initial_customers":len(customers)}
    def log(step, before, after, affected, reason):
        journal.append(dict(addım=step, əvvəl_sətir=before, sonra_sətir=after,
                            təsir_edən_sətir=int(affected), səbəb=reason))
    customers=deduplicate(customers,"customers","customer_id",stats,log)
    orders=deduplicate(orders,"orders","order_id",stats,log)
    customers=clean_customers(customers,stats,log)
    orders=clean_orders(orders,stats,log,outlier_limit,drop_outliers)
    joined=merge_orders(orders,customers,stats,log)
    return joined, customers, pd.DataFrame(journal), stats

def pivot(joined):
    done=joined.loc[joined.status=="completed"].copy()
    done["month"]=done.order_date.dt.strftime("%Y-%m")
    out=pd.pivot_table(done,index="city",columns="month",values="cents",aggfunc="sum",fill_value=0)
    return out.reindex(columns=MONTHS,fill_value=0).sort_index().astype("int64")
