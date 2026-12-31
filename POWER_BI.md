# Build the dashboard

1. Get data > Text/CSV: load the three files in `data/`.
2. Model view: orders[store_id] to stores[store_id], and returns[order_id] to orders[order_id]. For the second, set cross-filter direction to Both.
3. Create these measures:

        Total Orders = COUNTROWS(orders)
        Total Returns = COUNTROWS(returns)
        Return Rate % = DIVIDE([Total Returns], [Total Orders])
        Pending Over 24h = CALCULATE([Total Returns], returns[putaway_hours] > 24)

4. Add: three cards, return rate by category (bar), returns by reason (bar), pending returns by zone (bar), and a zone slicer.
