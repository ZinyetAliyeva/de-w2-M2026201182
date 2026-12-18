"""Validated many-to-one merge and unmatched customer audit."""

def merge_orders(orders, customers, stats, log):
    before=len(orders)
    joined=orders.merge(customers,on="customer_id",how="left",validate="many_to_one",indicator=True)
    stats["unmatched_customers"]=int((joined._merge=="left_only").sum())
    stats["unmatched_cents"]=int(joined.loc[joined._merge=="left_only","cents"].sum())
    log("merge_m1",before,len(joined),stats["unmatched_customers"],"many_to_one və indicator ilə müştərisiz sifarişləri müəyyən et.")
    joined=joined.loc[joined._merge=="both"].drop(columns="_merge").copy()
    log("unmatched_excluded",before,len(joined),stats["unmatched_customers"],"Şəhər və müştəri analizi üçün real müştərisi olmayan sifarişləri çıxar.")
    stats["final_orders"]=len(joined)
    stats["completed_orders"]=int((joined.status=="completed").sum())
    stats["completed_outliers"]=int(((joined.status=="completed") & joined.outlier).sum())
    stats["completed_outliers_cents"]=int(joined.loc[(joined.status=="completed") & joined.outlier,"cents"].sum())
    return joined
