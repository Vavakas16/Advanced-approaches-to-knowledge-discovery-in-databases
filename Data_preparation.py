import pandas as pd

# 1. Načtení 1. datasetu
df = pd.read_csv('Rates_and_Trends_in_Heart_Disease_and_Stroke_Mortality_Among_US_Adults__35___by_County__Age_Group__Race_Ethnicity__and_Sex___2000-2019.csv')


# vyfiltrování procentích hodnot
df = df[df['Data_Value_Unit'] != '%']

# V year byly hodnoty jako string, tak jsme je přveedli na číslo
df['Year'] = df['Year'].astype(int)

#Vyfiltrovani vsech sloupcu co maji jen jeden atribut nebo jsou nepotřebné nebo stejné

df = df.drop(columns=['GeographicLevel', 'DataSource','Class','Data_Value_Type', 'Data_Value_Footnote_Symbol','Data_Value_Footnote',
                      'Confidence_limit_Low', 'Confidence_limit_High', 'StratificationCategory1', 'Data_Value_Unit'
    , 'StratificationCategory2',  'StratificationCategory3', 'LocationID'])


# KOUKANI KDE JSOU NAN HODNOTY podle vytipovanych radku

#  Filtrování řádků, kde chybí Data_Value
missing = df[df['Data_Value'].isna()]
#  Spočítání počtu NaN podle kombinace Stratification2 a Stratification3
nan_counts = missing.groupby(['Stratification2', 'Stratification3']).size().reset_index(name='NaN_pocet')
#  Spočítání celkového počtu řádků pro každou kombinaci Stratification2 a Stratification3
total_counts = df.groupby(['Stratification2', 'Stratification3']).size().reset_index(name='Celkem_radku')

#  Spojení obou výsledků a výpočet procent
vysledek = total_counts.merge(nan_counts, on=['Stratification2', 'Stratification3'], how='left').fillna(0)
vysledek['NaN_pocet'] = vysledek['NaN_pocet'].astype(int)
vysledek['NaN_%'] = (vysledek['NaN_pocet'] / vysledek['Celkem_radku']) * 100
vysledek['NaN_%'] = vysledek['NaN_%'].round(2)

# Vyfiltrování řádků, které nechceme (kde Stratification3 == "Overall" a Stratification2 != "Overall")
mask = (df['Stratification3'] == 'Overall') & (df['Stratification2'] != 'Overall')
# Dropni tyto řádky
df = df[~mask]
df = df.drop(columns=['Stratification2'])

#Chceme zjistit distrikty, kde nejsou žádné hodnoty a vymazat je z databáze
#  Celkový počet řádků pro každou kombinaci LocationDesc + LocationAbbr
total_counts = df.groupby(['LocationDesc', 'LocationAbbr']).size().reset_index(name='Celkem_radku')

#  Počet řádků s NaN v Data_Value
nan_counts = df[df['Data_Value'].isna()] \
    .groupby(['LocationDesc', 'LocationAbbr']) \
    .size().reset_index(name='NaN_pocet')
#  Spojení a výpočet procent
vysledek = total_counts.merge(nan_counts, on=['LocationDesc', 'LocationAbbr'], how='left').fillna(0)
vysledek['NaN_pocet'] = vysledek['NaN_pocet'].astype(int)
vysledek['NaN_%'] = (vysledek['NaN_pocet'] / vysledek['Celkem_radku']) * 100
vysledek['NaN_%'] = vysledek['NaN_%'].round(2)
#  Filtrovat jen lokality s více než 99 % NaN
vysledek_99plus = vysledek[vysledek['NaN_%'] > 99]
#  Výpis výsledků
print("\n Lokality s více než 99 % chybějících hodnot:\n")
print(vysledek_99plus.to_string(index=False))
#  Výpis výsledků
lokality_k_odstraneni = vysledek_99plus[['LocationDesc', 'LocationAbbr']]
df = df.merge(lokality_k_odstraneni, on=['LocationDesc', 'LocationAbbr'], how='left', indicator=True)
df = df[df['_merge'] == 'left_only'].drop(columns=['_merge'])

#  Počty
pocet_lokalit = len(vysledek_99plus)
soucet_nan_radku = vysledek_99plus['NaN_pocet'].sum()

print(f"\n Počet lokalit s > 99 % NaN: {pocet_lokalit}")
print(f" Celkový počet chybějících řádků (NaN) v těchto lokalitách: {soucet_nan_radku}")

#Doplnění prazdných hodnot podle hodnot skupin podobných
df['is_estimated'] = df['Data_Value'].isna()

groupings = [
    ['LocationAbbr', 'LocationDesc', 'Stratification1', 'Stratification3'],
    ['LocationAbbr', 'LocationDesc', 'Stratification1'],
    ['LocationAbbr', 'LocationDesc'],
    ['LocationAbbr']
]

for grouping in groupings:
    mask = df['Data_Value'].isna()
    df.loc[mask, 'Data_Value'] = df.groupby(grouping)['Data_Value'].transform('mean')[mask]

df.drop(columns='is_estimated', inplace=True)

# Načtení druhého datasetu pro předpřípravu
df2 = pd.read_csv("cost_of_living_us - rodiny.csv")

# Sloupce, které chceme zprůměrovat (vše od housing_cost po median_family_income)
columns_to_average = [
    'housing_cost',
    'food_cost',
    'transportation_cost',
    'healthcare_cost',
    'other_necessities_cost',
    'childcare_cost',
    'taxes',
    'total_cost',
    'median_family_income'
]

# Group by stát a spočítej průměr pro vybrané sloupce
df2 = df2.groupby('state')[columns_to_average].mean()
df2.to_csv('second_database.csv', index=True)

# Finální spojení datasetů
data =pd.merge(df, df2, left_on='LocationAbbr', right_on='state', how='left')
# data = data.drop(columns=['state'])
data = data.rename(columns={
    'LocationDesc': 'County',
    'Data_Value': 'Data_Value(per_100_000)',
    'Stratification1': 'Age',
    'Stratification3': 'Sex',
    'LocationAbbr': 'State',
})

# Diskretizace dat pro použití v asociacních pravidlech
data['deaths_cat'] = pd.qcut(data['Data_Value(per_100_000)'], q=3, labels=['low', 'medium', 'high'])
data['food_cat'] = pd.cut(data['food_cost'], bins=2, labels=['low', 'high'])
data['healthcare_cat'] = pd.qcut(data['healthcare_cost'], q=2, labels=['low', 'high'])
data['family_income_cat'] = pd.cut(data['median_family_income'], bins=3, labels=['low', 'medium', 'high'])
data['transportation_cat'] = pd.cut(data['transportation_cost'], bins=2, labels=['low', 'high'])
data['necessities_cat'] = pd.cut(data['other_necessities_cost'], bins=2, labels=['low', 'high'])
data['childcare_cat'] = pd.cut(data['childcare_cost'], bins=2, labels=['low', 'high'])
data['housing_cat'] = pd.cut(data['housing_cost'], bins=2, labels=['low', 'high'])

# Uložení do csv
data.to_csv('dataset.csv', index=True)

