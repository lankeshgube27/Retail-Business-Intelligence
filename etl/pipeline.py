
import pandas as pd
from db_connection import engine
from pathlib import Path

# Project data folder
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

def extract_data():

    print("\nSTEP 1: Extracting data...")

    query = """
    SELECT
        o.order_id,
        o.order_date,
        o.order_status,
        c.customer_id,
        c.customer_name,
        c.city,
        p.product_name,
        oi.quantity,
        oi.unit_price,
        (oi.quantity * oi.unit_price) AS revenue

    FROM orders o

    JOIN customers c
        ON o.customer_id = c.customer_id

    JOIN order_items oi
        ON o.order_id = oi.order_id

    JOIN products p
        ON oi.product_id = p.product_id
    """

    df = pd.read_sql(query, engine)

    print("Records extracted:", len(df))

    return df


def transform_data(df):

    print("\nSTEP 2: Transforming data...")

    # Convert order date
    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    # Remove duplicate records
    df = df.drop_duplicates()

    # Remove invalid records
    df = df.dropna(
        subset=["order_id", "customer_id", "product_name"]
    )

    # Calculate revenue
    df["revenue"] = (
        df["quantity"] * df["unit_price"]
    )

    print("Clean records:", len(df))
    print("Total revenue:", df["revenue"].sum())

    return df


def load_data(df):

    print("\nSTEP 3: Loading processed data...")

    output_file = DATA_DIR / "retail_sales_clean.csv"

    df.to_csv(output_file, index=False)

    print("File saved:", output_file)


def main():

    print("================================")
    print("RETAIL DATA WAREHOUSE ETL")
    print("================================")

    data = extract_data()

    clean_data = transform_data(data)

    load_data(clean_data)

    print("\nETL PIPELINE COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
