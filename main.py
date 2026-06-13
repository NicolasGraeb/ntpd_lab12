import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import inspect

engine = create_engine("postgresql+psycopg2://postgres:bi@localhost:5432/ntpd", echo=True)

session = sessionmaker(bind=engine)
inspector = inspect(engine)
schemas = inspector.get_schema_names()

for schema in schemas:
    print("schema: %s" % schema)
    for table_name in inspector.get_table_names(schema=schema):
        for column in inspector.get_columns(table_name, schema=schema):
            print("Column: %s" % column)

# df = pd.read_csv("data/supermarket_sales.csv")
# df.to_sql("transactions", engine, if_exists="replace", index=False)
#
# print("Załadowano wierszy:", len(df))