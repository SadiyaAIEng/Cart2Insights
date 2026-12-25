# Cart2Insights---Ecommerce-and-Retail-Project
Cart2Insights – An end-to-end E-commerce &amp; Retail Analytics project using Python, PostgreSQL, SQL, and Streamlit to analyze sales performance, customer behaviour, seller performance, delivery efficiency, and customer satisfaction through data analytics and interactive business intelligence dashboards.


The project combines data understanding, data quality assessment, cleaning, feature engineering, exploratory data analysis, statistical testing, SQL analysis, and an interactive dashboard.


Project Highlights
- Data understanding: Explore the nine related source tables and their columns, data types, and relationships.
- Data quality analysis: Check missing values, duplicate records, data types, inconsistent values, outliers, and key uniqueness.
- Data cleaning: Handle missing values and duplicates, standardize values, correct data types, and prepare analysis-ready datasets.
- Feature engineering: Create order, customer, delivery, and seller-level analytical features.
- Exploratory data analysis: Perform univariate, bivariate, multivariate, trend, correlation, and distribution analysis.
- Statistical analysis: Apply an independent two-sample t-test, one-way ANOVA, and chi-square test to investigate business questions.
- SQL analysis: Store and query the cleaned data in PostgreSQL, including joins, aggregations, CTEs, and ranking queries.
- Interactive dashboard: Explore business metrics and analysis through a Streamlit application.

Dashboard Sections
The Streamlit dashboard contains the following sections:
1. Business Overview – revenue, orders, customers, sellers, average order value, average review score, monthly revenue, and category revenue.
2. Sales Analysis – monthly revenue trends, category revenue, top-selling products, and revenue by customer state.
3. Customer Analysis – customer distribution, repeat versus one-time customers, and high-spending customers.
4. Seller & Product Analysis – seller revenue and order performance, summarized by seller location.
5. Delivery Analysis – delivery status, average delivery time by state, and delivery status compared with customer ratings.
6. Customer Experience – review-score distribution and category-level review analysis.
7. Business Questions – select and execute predefined SQL queries, inspect their SQL, and view results.

Technology Stack
- Language: Python
- Data manipulation: Pandas, NumPy
- Database: PostgreSQL
- Database connectivity: SQLAlchemy, psycopg2
- Dashboard: Streamlit
- Analysis and visualization: Matplotlib, Seaborn
- Statistical analysis: SciPy, Statsmodels
- Development environment: Jupyter Notebook

Repository Structure
Ecommerce & Retail Cart2Insights Project/
├── app.py
├── queries.py
├── SQL - Verifying Database.sql
├── Dataset/                         # Source CSV files
├── Data/
│   ├── raw/                         # Original Olist CSV files
│   ├── Cleaned/                     # Cleaned CSV files
│   └── processed/
│       ├── customer_features.csv
│       ├── orders_features.csv
│       ├── seller_features.csv
│       └── eda/                     # Exported EDA summaries
└── Notebook/
    ├── Data Loading and Understanding .ipynb
    ├── Data Quality Analysis.ipynb
    ├── Data Cleaning.ipynb
    ├── Feature Engineering.ipynb
    ├── EDA - Exploratory Data Analysis.ipynb
    ├── Statistical Analysis.ipynb
    └── SQL .ipynb

    

Dashboard
Six sections: Business Overview, Sales Analysis, Customer Analysis, Seller & Product Analysis, Delivery Analysis, Customer Experience. Sidebar filters (purchase date range and customer state) are applied inside the SQL queries, and every page ends with an insight computed from the data.


Analysis Workflow
A suggested order for exploring the notebooks:
1. Data Loading and Understanding .ipynb
2. Data Quality Analysis.ipynb
3. Data Cleaning.ipynb
4. Feature Engineering.ipynb
5. EDA - Exploratory Data Analysis.ipynb
6. Statistical Analysis.ipynb
7. SQL .ipynb
The dashboard is launched separately using streamlit run app.py after PostgreSQL has been populated and the connection has been configured.


Notes and Limitations
- The dashboard queries PostgreSQL; placing CSV files in the repository alone does not start the dashboard. The database must be created and populated first.
- The seller analysis represents performance using seller city/state because the available dashboard query does not display seller names.
- Revenue calculations in the dashboard use item prices for the relevant queries; they should not automatically be interpreted as total customer payments including freight or other payment components.
- Results depend on the data loaded into the PostgreSQL database and the SQL definitions in queries.py.
Future Improvements
- Move database configuration to environment variables and provide a .env.example.
- Add interactive filters for date range, state, category, and order status.
- Add automated database setup and data-loading scripts.
- Add tests for SQL queries and data transformations.
- Improve dashboard navigation and add downloadable report functionality.

Author
Sadiya Halima
