import streamlit as st
import pandas as pd
from db import set_up,run_query, delete_all_data
from api_clients import fetch_products, clean , simulate_price_changes , store_prices , backfill
from alerts import check_alerts
from reports import price_summary, category_summary , recent_alerts, price_history
st.set_page_config(page_title="Price Monitor",page_icon ="",layout ="wide")
st.title("Price Monitor")

set_up()
#sidebar
st.sidebar.header("Actions")
simulate =st.sidebar.checkbox("Simulate price changes", value =True)
alert_percent =st.sidebar.slider("Alert%", 1 , 20,2)
if st.sidebar.button("Fetch new price"):
    raw=fetch_products()
    fresh =clean(raw)
    if simulate:
     fresh=simulate_price_changes(fresh)
    store_prices(fresh)
    msgs =check_alerts(alert_percent)
    st.sidebar.success(f"Saved{len(fresh)} prices.{len(msgs)}alert(s).")
    for m in msgs:
        st.sidebar.write(m)
if st.sidebar.button("add demo history(14 days)"):
   raw=fetch_products()
   backfill(clean(raw),14)
   st.sidebar.success("Added 14 days history")
st.sidebar.divider()
sure =st.sidebar.checkbox("I want to delete all data")
if st.sidebar.button("Delete all data",disabled =not sure):
   delete_all_data()
   st.sidebar.warning("All data deleted")
#TOP METRICS
numbers = run_query("""
    SELECT (SELECT COUNT(*) FROM products) AS products,
           (SELECT COUNT(*) FROM price_history) AS records,
            (SELECT COUNT(*) FROM alerts) AS alerts,
            (SELECT MAX(checked_at) FROM price_history) AS last_update
""")[0]

c1,c2,c3,c4=st.columns(4)
c1.metric("products", numbers["products"])
c2.metric("price records", numbers["records"])
c3.metric("Alerts",numbers["alerts"])
c4.metric("Last update",str(numbers["last_update"])[:16] if numbers["last_update"] else"-")


if numbers["records"]==0:
   st.info("No data yet. Click 'Add demo history ' then 'fetch new prices'. ")
   st.stop()

summary =pd.DataFrame(price_summary())
#Tabs
tab1,tab2,tab3,tab4 =st.tabs(["Products","Alerts","Price history","Reports"])

with tab1:
   search = st.text_input("Search product")
   cat=st.selectbox("Category",["All"]+sorted( summary ["category"].unique()))
   tb1 =summary
   if search:
    tb1=tb1[tb1["title"].str.contains(search,case=False)]
    
    if cat!="All":
        tb1=tb1[tb1["category"]==cat]
        st.dataframe(tb1,hide_index =True)

        st.subheader("Good time to buy")
        deals=summary[(summary["checked"]>1)&(summary["current"]<=summary["lowest"]*1.01)]
        st.dataframe(deals[["title","current","lowest"]],hide_index =True)

with tab2:
    alert_df = pd.DataFrame (recent_alerts())
    if alert_df.empty:
        st.info("No alerts yet.")
    else:
        st.dataframe(alert_df, hide_index =True)

with tab3:
    names = dict(zip(summary["title"], summary["id"]))

    if not names:
        st.info("No products available.")
    else:
        chosen = st.selectbox("Choose product", list(names))
        product_id = names.get(chosen)
        if product_id is not None:
            rows = price_history(int(product_id))
            hist = pd.DataFrame(rows, columns=["checked_at", "price"])
            if hist.empty:
                st.info("No price history available for this product yet")
            else:
                st.line_chart(hist.set_index("checked_at")["price"])

        cc1,cc2,cc3 =st.columns(3)
        cc1.metric("Lowest", hist["price"].min())
        cc2.metric("Highest", hist["price"].max())
        cc3.metric("Latest", hist["price"].iloc[-1])
   

with tab4:
      st.subheader("Biggest swing(top8)")
      if not summary.empty:
           if "swing_pct" not in summary.columns and {"max_price", "min_price"}.issubset(summary.columns):
            summary["swing_pct"] = ((summary["max_price"] - summary["min_price"]) / summary["min_price"]) * 100

      if "swing_pct" in summary.columns:
        top=summary.sort_values("swing_pct",ascending=False).head(8)
        st.bar_chart(top.set_index("title")["swing_pct"])
      else:
         st.warning(f"Missing 'swing_pct' . Available columns: {list(summary.columns)}")

      st.subheader("Category averages")
      st.dataframe(pd.DataFrame(category_summary()),hide_index=True)


      st.download_button(
         "Download CSV",
         summary.to_csv(index=False),
         file_name="price_report.csv",
         mime="text/csv"
      )