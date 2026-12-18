"""Order status, amount, date and extreme value rules."""
import pandas as pd
from src.rules import STATUS, OUTLIER_LIMIT

def clean_orders(orders, stats, log, outlier_limit=OUTLIER_LIMIT, drop_outliers=False):
    before=len(orders)
    status=orders.status.str.strip().str.lower()
    stats["status_normalized"]=int((orders.status!=status).sum())
    orders["status"]=status
    if not orders.status.isin(STATUS).all(): raise ValueError("Unknown status")
    log("status_normalization",before,before,stats["status_normalized"],"Completed → completed; kapitalizasiya fərqini aradan qaldır.")
    # Audit each row removal separately.
    amount=pd.to_numeric(orders.amount,errors="coerce")
    missing=amount.isna()
    stats["missing_amount"]=int(missing.sum())
    orders=orders.loc[~missing].copy()
    orders["amount"]=amount.loc[~missing]
    log("missing_amount",before,len(orders),stats["missing_amount"],"Məbləğ bilinmirsə gəlir hesabına uydurma rəqəm daxil etmə.")
    before=len(orders)
    neg=orders.amount<0
    stats["negative_amount"]=int(neg.sum())
    orders=orders.loc[~neg].copy()
    log("negative_amount",before,len(orders),stats["negative_amount"],"Satış məbləği mənfi ola bilməz; qaytarma kodu yoxdur.")
    before=len(orders)
    dates=pd.to_datetime(orders.order_date,format="%d.%m.%Y",errors="coerce")
    stats["invalid_date"]=int(dates.isna().sum())
    invalid=dates.isna()
    orders=orders.loc[~invalid].copy()
    orders["order_date"]=dates.loc[~invalid]
    log("invalid_date",before,len(orders),stats["invalid_date"],"Parse edilməyən tarixləri çıxar.")
    before=len(orders)
    future=orders.order_date.dt.year!=2026
    stats["outside_year"]=int(future.sum())
    orders=orders.loc[~future].copy()
    log("outside_2026",before,len(orders),stats["outside_year"],"Fərdi analiz 2026-cı il üçündür; 2027 tarixləri kənarda.")
    before=len(orders)
    high=orders.amount>outlier_limit
    stats["outliers_flagged"]=int(high.sum())
    stats["outliers_cents"]=int((orders.loc[high,"amount"]*100).round().sum())
    orders["outlier"]=high
    if drop_outliers: orders=orders.loc[~high].copy()
    log("outliers",before,len(orders),stats["outliers_flagged"],
        f">{outlier_limit} AZN: " + ("həssaslıq sınağı üçün çıxar." if drop_outliers else "şübhəli kimi işarələ, təsdiqsiz silmə."))
    orders["cents"]=(orders.amount*100).round().astype("int64")
    return orders
