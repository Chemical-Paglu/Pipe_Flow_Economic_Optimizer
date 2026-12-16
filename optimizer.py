import pandas as pd
def load_pipe_catalog(filepath):
    if filepath.lower().endswith(".csv") :
        df = pd.read_csv(filepath)
    elif filepath.lower().endswith(".xlsx"):
        df = pd.read_excel(filepath)
    else:
        raise ValueError("Please enter file with correct file name and extension like .csv or .xlsx")
    required_columns = ["NPS", "Inner_Diameter_m", "Roughness_m", "Cost_per_m_INR"]
    for i in required_columns:
        if i not in df.columns:
            raise ValueError("Invalid Columns names it should be (NPS,Inner_Diameter_m, Roughness_m,Cost_per_m_INR)")
    if df[required_columns].isnull().any().any():
        raise ValueError("Your given Catalogue contains blank cell in required column")
    if (df["Inner_Diameter_m"] <=0).any() :
        raise ValueError("Invalid value Inner Diameter of Pipe Cannot be 0 or Negative")
    if (df["Roughness_m"] <0).any() :
            raise ValueError("Invalid value Roughness of Pipe Cannot be Negative")
    if (df["Cost_per_m_INR"] <=0).any() :
            raise ValueError("Invalid value Cost_per_m_INR of Pipe Cannot be 0 or Negative")
    return df
if __name__ == "__main__":
    catalog = load_pipe_catalog("pipe_catalog.csv")
    print(catalog)