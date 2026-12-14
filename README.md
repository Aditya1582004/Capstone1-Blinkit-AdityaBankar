# Capstone1-Blinkit-AdityaBankar




Blinkit – Quick-Commerce Delivery SLA Diagnostic
Data period: 2–29 November 2026
On-time rule: delivery_minutes <= 10
Target: 90% in each city
Money: INR

The project data is synthetic. It does not show Blinkit's actual performance.

Part A: Clean Data and Baseline
A1. Data cleaning
Run the cleaning script:

python clean.py
The script removes exact duplicate rows and test records. It then joins dark_stores.csv using store_id, replaces the city values and adds the cluster. It saves orders_clean.csv.

Reconciliation item	Rows
Raw rows	20,702
Exact duplicates removed	240
Test records removed	30
Clean rows	20,432
Cancelled	660
Delivered	19,772
If duplicates are not removed, some orders are counted more than once. If test records are not removed, test data is included in the results. If the store lookup is skipped, city names are not standardised and cluster information is missing.

All six counts match the project checkpoints.

A2. SLA Compliance KPI card
Field	Answer
Name	SLA Compliance
Definition	Percentage of delivered orders completed within 10 minutes
Question Answered	What percentage of delivered orders met the 10-minute promise?
Formula	On-time delivered orders ÷ delivered orders × 100
Counted On	Delivered orders only
Cut By	City, week, day-part, cluster and category
Target	90% in every city
Starting Point	84.26% using <= 10
Owner	Regional Operations Director
Source	orders_clean.csv
Rule	On-time orders	Delivered orders	Compliance
<= 10 minutes	16,659	19,772	84.26%
< 10 minutes	16,486	19,772	83.38%
Exactly 10.0 minutes	173	—	—
Publish 84.26% using <= 10. The project says an order delivered in 10 minutes is on time. The < 10 rule would incorrectly count the 173 orders delivered in exactly 10.0 minutes as late.

A3. Baseline in SQL
The SQLite queries are in sql/baseline.sql. The weekly query uses STRFTIME('%W', order_ts). Calendar weeks 44–47 are project weeks 1–4.

Run the pandas comparison:

python analysis.py
Overall compliance: 16,659 on-time orders out of 19,772 delivered orders = 84.26%.

City	Delivered orders	On-time orders	Compliance
Bengaluru	9,825	8,343	84.92%
Mumbai	9,947	8,316	83.60%
Project week	Calendar week	Delivered orders	On-time orders	Compliance
1	44	4,936	4,270	86.51%
2	45	4,960	4,242	85.52%
3	46	4,935	4,132	83.73%
4	47	4,941	4,015	81.26%
The SQL and pandas overall and city results match.

A4. Stakeholders
Role	Interest	Influence	Action
Regional Operations Director	High	High	Manage closely
City Operations Heads	High	High	Manage closely
Dark-Store Managers	High	Medium	Keep informed and involved
Finance	Medium	High	Keep satisfied
Data Team	High	Medium	Keep involved
Ask	Need	Build
Find where 10-minute SLA misses come from in Mumbai and Bengaluru.	Results by city, time, cluster and category.	Clean data, SQL and pandas analysis, and dashboard specification.
Need sentence: The Regional Operations Director needs to review SLA results by city, day-part and cluster every week so that the largest gaps can be reviewed.

Part B: Segment and Diagnose
Use cleaned, delivered orders. A late order has delivery_minutes > 10.

B1. Compliance by time of day
The SQL query is in sql/time_of_day.sql. It uses CASE WHEN and converts the hour from STRFTIME to an integer.

Day-part	Orders	Late orders	Compliance
Morning	3,509	274	92.19%
Midday	3,253	240	92.62%
Afternoon	3,739	268	92.83%
Evening	7,387	2,197	70.26%
Night	1,884	134	92.89%
Evening compliance is much lower than the other four day-parts. The other four are above the 90% target.

B2. Cluster ranking
The SQL query uses a CTE and DENSE_RANK(). It is in sql/cluster_ranking.sql. Rank 1 is the highest late rate within each city.

City	Cluster	Orders	Late orders	Compliance	Rank
Bengaluru	Whitefield	2,478	633	74.46%	1
Bengaluru	Koramangala	2,473	289	88.31%	2
Bengaluru	Indiranagar	2,399	276	88.50%	3
Bengaluru	HSR Layout	2,475	284	88.53%	4
Mumbai	Lower Parel	2,534	420	83.43%	1
Mumbai	Andheri West	2,466	404	83.62%	2
Mumbai	Powai	2,460	402	83.66%	3
Mumbai	Bandra	2,487	405	83.72%	4
Whitefield has the lowest compliance in Bengaluru. Mumbai's cluster results are close, so the rank differences are small.

B3. Category analysis
The category analysis and the city and day-part splits are in analysis.py. They use pandas.

Category	Orders	Late orders	Compliance
Fruits & Vegetables	3,874	772	80.07%
Ice Cream & Frozen	2,387	404	83.08%
Personal Care & Household	1,877	285	84.82%
Grocery & Staples	5,429	784	85.56%
Dairy & Bakery	2,912	409	85.95%
Snacks & Beverages	3,293	459	86.06%
The two weakest categories are Fruits & Vegetables and Ice Cream & Frozen.

Category	City	Orders	Compliance
Fruits & Vegetables	Bengaluru	1,906	85.99%
Fruits & Vegetables	Mumbai	1,968	74.34%
Ice Cream & Frozen	Bengaluru	1,176	81.89%
Ice Cream & Frozen	Mumbai	1,211	84.23%
Category	Period	Orders	Compliance
Fruits & Vegetables	Evening	1,229	61.35%
Fruits & Vegetables	Other hours	2,645	88.77%
Ice Cream & Frozen	Evening	1,186	72.34%
Ice Cream & Frozen	Other hours	1,201	93.67%
Fruits & Vegetables has lower compliance in Mumbai than in Bengaluru and is also weaker in Evening. Ice Cream & Frozen is not weak in both cities; its compliance outside Evening is 93.67%.

B4. Top 3 bottleneck patterns
Formula: excess late orders = late orders in segment − orders in segment × overall late rate.

The overall late rate is 15.74%.

Rank	Segment family	Segment	Orders	Compliance	Excess late orders
1	Day-part	Evening	7,387	70.26%	1,033.95
2	Cluster	Whitefield	2,478	74.46%	242.85
3	City × category	Mumbai × Fruits & Vegetables	1,968	74.34%	195.15
Evening: It has the highest excess late orders among the day-parts. Hypothesis: Evening demand may add pressure to order preparation or dispatch. The data cannot confirm this.
Whitefield: It has the highest excess late orders among the clusters. Hypothesis: Delivery distance may contribute. The data does not prove this.
Mumbai × Fruits & Vegetables: This is the highest excess late-order city-category pair. Hypothesis: Product handling or preparation may contribute. The data does not show these processes.
B5. Evidence checks and confidence intervals
The calculations use the formulas in the project brief:

gap = mean minutes (segment) − mean minutes (comparison)
SE = √(s1²/n1 + s2²/n2)
95% CI = gap ± 1.96 × SE
Segment	Comparison group	Gap (minutes)	SE	95% CI	Includes zero?
Evening	All other day-parts	2.0768	0.0388	2.0007 to 2.1529	No
Whitefield	All other clusters	1.3415	0.0553	1.2332 to 1.4499	No
Mumbai × Fruits & Vegetables	Other Mumbai categories	1.3263	0.0638	1.2013 to 1.4512	No
Ice Cream & Frozen vs Grocery & Staples (all hours)	Grocery & Staples	0.2296	0.0670	0.0984 to 0.3609	No
Ice Cream & Frozen vs Grocery & Staples (outside Evening)	Grocery & Staples outside Evening	-0.1105	0.0687	-0.2451 to 0.0241	Yes
The three B4 patterns have intervals that do not include zero. The Ice Cream & Frozen comparison does not show a difference outside Evening because that interval includes zero. Its weakness is concentrated in Evening.

Part C: Dashboard Specification
The dashboard details are in dashboard_spec.md.

C1. Five worksheets
Compliance big number against the 90% target.
Compliance by week.
Compliance by day-part.
Compliance by cluster, green at or above 90% and red below 90%.
Compliance by category.
The dashboard specification gives the question, chart type, Columns shelf, Rows shelf, Marks colour, filters and values for each worksheet.

C2. Interactivity
A City filter applies to all worksheets.
A Top-N integer parameter filters the cluster chart by excess late orders. Current value: 5; range: 3 to 8.
Mark annotation: “Overall compliance: 84.26%, below the 90% target.” It refers to 16,659 on-time orders out of 19,772 delivered orders.
Point annotation: “Evening compliance is 70.26% (2,197 late orders out of 7,387).”
Area annotation: “Compliance declined from 86.51% in week 1 to 81.26% in week 4.”
C3. Layout and refresh
The dashboard uses a 1200 × 768 canvas. It places the header and City filter first, followed by the KPI, weekly and day-part views, cluster view and category view.

Recommend a daily refresh. Real-time refresh would add processing and maintenance cost for this four-week diagnostic.

Part D: AI-Assisted Analysis with Verification
D1. First-read AI prompt
Task: Review orders_raw.csv before cleaning.

Context: Columns: order_id (text), customer_id (text), store_id (text), city (text), order_ts (timestamp text), category (text), items (integer), order_value_inr (numeric INR), distance_km (numeric), delivery_minutes (numeric; blank for cancelled orders), and status (text: delivered or cancelled). An order is on time when delivery_minutes <= 10.

Constraints: Use only these columns. Calculate all numbers with code. List assumptions instead of guessing. Say when a number cannot be computed.

Format: Report row and column counts, date range, column profile, data-quality issues, three headline numbers with the code used, and questions for the data owner.

D2. Eight errors in the supplied AI draft
#	Draft claim	Correct statement and proof	Error type
1	“The file holds 20,702 orders.”	20,702 is the raw row count. It includes 240 duplicates and 30 test records. After cleaning, 20,432 rows remain. Proof: len(raw), raw.duplicated().sum(), and (raw.customer_id == 'test_01').sum().	Raw rows described as final orders
2	“Mumbai delivered 3,380 orders.”	Mumbai has 9,947 delivered orders. Proof: delivered.groupby('city').size().	Wrong figure
3	“Average customer satisfaction is 4.2 out of 5.”	This cannot be calculated because there is no customer satisfaction column. Proof: raw.columns.tolist().	Column is not available
4	“Average delivery takes 7.7 minutes, so almost every order meets the promise.”	Average delivery time is about 7.68 minutes, but compliance is 84.26%. Proof: delivered.delivery_minutes.mean() and (delivered.delivery_minutes <= 10).mean().	Incorrect conclusion from an average
5	“The fastest delivery took 1.0 minute.”	The minimum delivered time is 2.6 minutes. Proof: delivered.delivery_minutes.min().	Wrong figure
6	“The fall from week 1 to week 4 is 12 points.”	Compliance fell from 86.51% to 81.26%, a 5.25 percentage-point fall. Proof: 86.51 - 81.26.	Wrong calculation
7	“Late deliveries are caused by a shortage of riders.”	Cause unknown. The data has no rider or staffing columns. Proof: raw.columns.tolist().	Unsupported cause
8	“Delays are skyrocketing everywhere, so the worst cluster should be closed.”	The results do not show that every cluster is worsening or that a cluster should be closed. Whitefield has the lowest compliance in Bengaluru; Mumbai cluster results are close. Proof: B2 cluster results.	Unsupported generalisation and action
D3. Reusable pipeline
pipeline.py contains these functions:

clean(raw, stores)
check(raw, clean)
summarize(clean)
The raw file name is set in one line in the script. Run:

python pipeline.py
The run output is:

Raw rows                     20702
Exact duplicates removed      240
Test records removed           30
Clean rows                   20432
Cancelled                      660
Delivered                    19772

Overall compliance: 84.255513% (16659/19772)

Compliance by city:
Bengaluru 9825 orders, 8343 on time, 84.9160%
Mumbai    9947 orders, 8316 on time, 83.6031%

Worst cluster within city:
Bengaluru Whitefield: 2478 orders, 633 late, 25.5448% late rate
Mumbai Lower Parel: 2534 orders, 420 late, 16.5746% late rate
Part E: Decision, Explainer, Extension and Quality
E1. Decision memo
Decision Required
Review Evening operations, Bengaluru's Whitefield cluster and Mumbai Fruits & Vegetables because these are the three largest bottleneck patterns by excess late orders.

What We Found
There were 19,772 delivered orders. Of these, 16,659 were on time, giving 84.26% compliance. The target is 90% in each city. Bengaluru compliance was 84.92% and Mumbai compliance was 83.60%.

Evidence
Pattern	Orders	Compliance	Excess late orders
Evening	7,387	70.26%	1,033.95
Whitefield	2,478	74.46%	242.85
Mumbai × Fruits & Vegetables	1,968	74.34%	195.15
Recommendation
Review Evening operations. Owner: City Operations Heads. Due date: Not provided in the project brief.
Review Whitefield results. Owner: Bengaluru City Operations Head. Due date: Not provided in the project brief.
Review Mumbai Fruits & Vegetables results. Owner: Mumbai City Operations Head. Due date: Not provided in the project brief.
Track city compliance against the 90% target. Owner: Data Team. Due date: Not provided in the project brief.
Next Steps
Check the patterns against operational information before making changes.

Limitations
Cause unknown. The data has no rider, weather, staffing or preparation-time columns. The data is synthetic. Ice Cream & Frozen is not a separate bottleneck outside Evening because its comparison interval includes zero.

E2. Manager explainer
84% compliance means about 84 out of every 100 delivered orders reached the customer within 10 minutes. The other orders took more than 10 minutes. The promise applies to each order, not to the average. An average below 8 minutes can still include orders that took more than 10 minutes. A 95% interval gives a range for the difference in average delivery time between a segment and its comparison group. If the interval includes zero, it does not clearly show a difference. The interval does not tell us the cause of a delay.

E3. One extension: X3 weekly trend
The SQL is in sql/extension.sql.

Week	Delivered orders	Evening orders	Evening share	Evening compliance	Outside-Evening compliance
1	4,936	1,732	35.09%	75.81%	92.29%
2	4,960	1,786	36.01%	72.17%	93.04%
3	4,935	1,863	37.75%	69.03%	92.64%
4	4,941	2,006	40.60%	64.91%	92.44%
From week 1 to week 4, the Evening share increased and Evening compliance decreased. Outside-Evening compliance stayed similar. The weekly fall is seen alongside both changes. This does not prove a cause.



