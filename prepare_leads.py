from pymongo import MongoClient
import pandas as pd
import re
from dateutil import parser



#mongodb connection

client = MongoClient("mongodb://localhost:27017/")

db =  client["agrifabrix"]

leads_collection = db["leads"]

query = {"is_it_converted":{ "$exists": True}}

docs = list(leads_collection.find(query))

print(f"docs length:{len(docs)}")

# convert docs json to pandas dataframe

df = pd.json_normalize(docs)

# print(df.columns.tolist()[:]) # print first 20 column names
# print(df.head(3)) # print first 3 rows of dataframe

#cleaning starts here 
#1.normalize the column name

def clean_colname(col):
    #make all columns lowercase and with undrscores-seperated
    return(
        col.strip()
        .replace(" ","_")
        .replace("-","_")
        .replace(".","_")
        .replace("$","_")
        .lower()
    )
df.columns = [clean_colname(c) for c in df.columns]
# print(df.columns.tolist(),"columns")

#2.parse the date columns from mongo/json format to realtime values

def parse_date(x):
    """Convert mixed date formats and Mongo $date objects to pandas datetime."""
    if pd.isna(x):
        return pd.NaT
    if isinstance(x,dict) and "$date" in x:
        return pd.to_datetime(x["$date"])
    try:
        return pd.to_datetime(x)
    except Exception:
        try:
            return parser.parse(str(x))
        except  Exception:
            return pd.NaT
for c in [col for col in df.columns if "date" in col]:
    df[c] = df[c].apply(parse_date)

print(df[[c for c in df.columns if "date" in c]].head(3),"date columns")
      








