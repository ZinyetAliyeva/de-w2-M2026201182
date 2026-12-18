import tempfile
import unittest
from pathlib import Path
import pandas as pd
from src.clean_pandas import cleaning, pivot
from src.clean_polars import lazy_pipeline

class RulesTest(unittest.TestCase):
    def test_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            orders=p/"orders.csv"
            customers=p/"customers.jsonl"
            customers.write_text('{"customer_id":1,"city":"BAKU","email":null,"phone":"050-1234567"}\n'*2, encoding="utf-8")
            orders.write_text('order_id,customer_id,order_date,status,amount\n'
                '1,1,01.01.2026,Completed,10.00\n'
                '1,1,01.01.2026,Completed,10.00\n'
                '2,1,02.01.2026,new,N/A\n'
                '3,1,02.01.2026,completed,-3.00\n'
                '4,1,15.03.2027,completed,100\n'
                '5,2,05.01.2026,completed,20\n'
                '6,1,05.01.2026,completed,2000\n',encoding="utf-8")
            clean,customer,log,s=cleaning(orders,customers)
            self.assertEqual(s["final_orders"],2)
            self.assertEqual(s["unmatched_customers"],1)
            self.assertEqual(s["outliers_flagged"],1)
            self.assertEqual(customer.iloc[0].phone,"+994501234567")
            a=pivot(clean)
            b=lazy_pipeline(orders,customers).collect().to_pandas().set_index("city").sort_index()
            b.columns.name=a.columns.name
            pd.testing.assert_frame_equal(a,b,check_dtype=False)
            self.assertEqual(a.loc["Bakı","2026-01"],201000)

if __name__=="__main__":
    unittest.main()
