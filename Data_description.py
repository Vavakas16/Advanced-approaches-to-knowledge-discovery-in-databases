import pandas as pd

df = pd.read_csv("Rates_and_Trends_in_Heart_Disease_and_Stroke_Mortality_Among_US_2000-2019.csv")

# Přehled o datech
df_info = df.info()

# Počet proměnných a jejich typy
df_dtypes = df.dtypes.value_counts()

# Počet unikátních hodnot u kategoriálních proměnných
categorical_summary_df = df.select_dtypes(include=['object']).nunique()
# Počet číselných proměnných a jejich typ
numerical_summary_df = df.select_dtypes(include=['number']).describe()

# Ukázka prvních řádků
df_head = df.head()

print(f"info:{df_info}")
print(f"types:{df_dtypes}")
print(f"kategoriální:{categorical_summary_df}")
print(f"numerické:{numerical_summary_df}")

num_unique_years = df["Year"].nunique()
num_unique_Data_value_unit = df["Data_Value_Unit"].nunique()
num_unique_Data_value_Type = df["Data_Value_Type"].nunique()

num_unique_codes = df["LocationAbbr"].nunique()
num_unique_desc = df["LocationDesc"].nunique()
num_unique_location = df["LocationID"].nunique()


print(f"Počet unikátních let v Year: {num_unique_years}")
print(f"Počet unikátních Data_Value_Unit: {num_unique_Data_value_unit}")
print(f"Počet unikátních Data_Value_Type: {num_unique_Data_value_Type}")

print(f"Počet unikátních kódů v LocationAbbr: {num_unique_codes}")
print(f"Počet unikátních destinací v LocationDesc: {num_unique_desc}")
print(f"Počet unikátních destinací v LocationID: {num_unique_location}")



unique_years = df["Year"].unique()
print(f"Seznam unikátních let: {unique_years}")

unique_Data_Value_Unit = df["Data_Value_Unit"].unique()
print(f"Seznam unikátních Data_Value_Unit: {unique_Data_Value_Unit}")

unique_Data_Value_Type = df["Data_Value_Type"].unique()
print(f"Seznam unikátních Data_Value_Type: {unique_Data_Value_Type}")

unique_codes = df["LocationAbbr"].unique()
print(f"Seznam unikátních kódů: {unique_codes}")

unique_desc = df["LocationDesc"].unique()
print(f"Seznam unikátních destinací: {unique_desc}")

unique_location = df["LocationID"].unique()
print(f"Seznam unikátních ID: {unique_location}")


print(df["Year"].value_counts())