from sqlalchemy import create_engine
import pandas as pd
from config import DATABASE_PATH


def save_df_to_sql(df: pd.DataFrame, table_name: str, if_exists: str = 'replace'):
    engine = create_engine(f"sqlite:///{DATABASE_PATH}")
    df.to_sql(table_name, con=engine, if_exists=if_exists, index=False)
