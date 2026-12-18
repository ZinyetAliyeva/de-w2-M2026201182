"""City-month pivot and first-to-second order interval."""
from src.clean_pandas import pivot

def analytics(joined):
    table=pivot(joined)
    # Use explicit grouped rank to align dates by customer_id, not row index.
    x=joined.sort_values(["customer_id","order_date","order_id"]).copy()
    x["rank"]=x.groupby("customer_id").cumcount()
    two=x[x["rank"]<2].pivot(index="customer_id",columns="rank",values="order_date")
    gaps=(two[1]-two[0]).dt.days.dropna()
    month=table.sum(axis=0)
    city=table.sum(axis=1)
    maximum=table.stack().idxmax()
    result={"customers_with_2_orders":len(gaps),"median_days":float(gaps.median()),
            "max_month":str(month.idxmax()),"max_month_cents":int(month.max()),
            "max_city":str(city.idxmax()),"max_city_cents":int(city.max()),
            "top_cell_city":maximum[0],"top_cell_month":maximum[1],
            "top_cell_cents":int(table.stack().max()),"revenue_cents":int(table.to_numpy().sum())}
    return table, result
