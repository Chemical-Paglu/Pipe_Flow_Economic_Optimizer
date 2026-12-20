import pandas as pd
import matplotlib.pyplot as plt
from hydraulics import calculate_k_total
from economics import evaluate_catalog_pipe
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
def optimize_pipe_size (catalog_dataframe,discharge,pipe_length,fluid_density,dynamic_viscosity,pump_efficiency,annual_operating_hours,electricity_tariff,installation_factor,interest_rate,plant_lifetime,total_fitting_resistance = 0.0,elevation_change = 0.0,v_min=0.5,v_max=3.0,max_dp_per_100m_bar = 0.5,only_common_epc=True):
    if v_min <0 :
        raise ValueError("Please enter Minimum Velocity of fluid to be greater than 0")
    elif v_max <= v_min :
        raise ValueError("Please enter Maximum Velocity of fluid to be Greater than Minimum Velocity")
    elif max_dp_per_100m_bar <=0.0:
        raise ValueError("Please enter Correct value of Max_dp_per_100m it should be greater than 0 and never be negative")
    Final_result = []
    optimal_pipe_finally = None
    lowest_total_annualized_cost = None
    for index,row_data in catalog_dataframe.iterrows():
        net_pipe_size = row_data["NPS"]
        diameter = row_data["Inner_Diameter_m"]
        roughness = row_data["Roughness_m"]
        cost_per_m = row_data["Cost_per_m_INR"]
        meterics = evaluate_catalog_pipe(discharge=discharge,length=pipe_length,diameter=diameter,absolute_roughness=roughness,density=fluid_density,viscosity=dynamic_viscosity,efficiency=pump_efficiency,operating_hours=annual_operating_hours,electricity_tariff=electricity_tariff,cost_per_m=cost_per_m,installation_factor=installation_factor,interest=interest_rate,plant_lifetime=plant_lifetime,k_fittings=total_fitting_resistance,elevation_change=elevation_change)
        pipe_failure_reasons = []
        if meterics["Velocity"] <v_min:
            pipe_failure_reasons.append("Velocity < v_min")
        if meterics["Velocity"] >v_max:
            pipe_failure_reasons.append("Velocity >v_max")
        if meterics["dP_per_100m_bar"] > max_dp_per_100m_bar:
            pipe_failure_reasons.append("dp/100m > limit")
        if only_common_epc==True:
            if "Common_EPC_Size" in catalog_dataframe.columns:
                if row_data["Common_EPC_Size"]=="No":
                    pipe_failure_reasons.append("Non-standard EPC size")
        if len(pipe_failure_reasons)==0:
            Analysis = True
            status = "OK"
        else:
            Analysis = False
            status = ";".join(pipe_failure_reasons)
        pipe_result = {"NPS":net_pipe_size,"Inner_Diameter_m":diameter,"Velocity_m_s":meterics["Velocity"],"dp_per_100m_bar":meterics["dP_per_100m_bar"],"Pumping_Power_kW":meterics["Pumping Power"]/1000,"Annual_OPEX_INR":meterics["Annual OPEX"],"Annual_CAPEX_INR":meterics["Annual CAPEX"],"Total_Annulaized_Cost":meterics["Total Annualized Costs"],"Feasible":Analysis,"Status":status}
        Final_result.append(pipe_result)
        if Analysis==True:
            if lowest_total_annualized_cost == None or pipe_result["Total_Annulaized_Cost"] <lowest_total_annualized_cost:
                lowest_total_annualized_cost = pipe_result["Total_Annulaized_Cost"]
                optimal_pipe_finally = pipe_result
    pipe_result_Data_Frame = pd.DataFrame(Final_result)
    return pipe_result_Data_Frame,optimal_pipe_finally
def plot_total_annualised_cost_tradeoff(result_data_frame,optimal_pipe,filename="total_annualised_cost_tradeoff.png"):
    diameters_mm = result_data_frame["Inner_Diameter_m"]*1000
    capex_lakhs = result_data_frame["Annual_CAPEX_INR"]/100000
    opex_lakhs = result_data_frame["Annual_OPEX_INR"]/100000
    plot_total_annualised_cost_lakhs = result_data_frame["Total_Annulaized_Cost"]/100000
    feasible_diameter = []
    feasible_total_annulized_cost = []
    infeasible_diameter = []
    infeasible_total_annulized_cost = []
    for index,row_data in result_data_frame.iterrows():
        dia_mm = row_data["Inner_Diameter_m"]*1000
        total_annualised_cost = row_data["Total_Annulaized_Cost"]/100000
        if row_data["Feasible"]== True:
            feasible_diameter.append(dia_mm)
            feasible_total_annulized_cost.append(total_annualised_cost)
        else:
            infeasible_diameter.append(dia_mm)
            infeasible_total_annulized_cost.append(total_annualised_cost)
    plt.figure(figsize=(10,6))
    plt.plot(diameters_mm,capex_lakhs,linestyle="--",color="blue",label ="Annual CAPEX")
    plt.plot(diameters_mm,opex_lakhs,linestyle = "--",color = "orange",label="Annual OPEX")
    plt.plot(diameters_mm,plot_total_annualised_cost_lakhs,linewidth=2.5,color = "black",label="Total Annualized Cost(TAC)")
    plt.scatter(feasible_diameter,feasible_total_annulized_cost,color ="green",marker="o",s=70,zorder=4,label = "Feasible EPC Pipe")
    plt.scatter(infeasible_diameter,infeasible_total_annulized_cost,color ="red",marker="x",s=70,zorder=4,label = "Infeasible Pipe")
    if optimal_pipe is not None:
        optimal_diameter = optimal_pipe["Inner_Diameter_m"]*1000
        optimal_pipe_total_annualized_cost = optimal_pipe["Total_Annulaized_Cost"]/100000
        plt.scatter(optimal_diameter,optimal_pipe_total_annualized_cost,color="gold",edgecolors="black",marker="*",s=300,zorder = 5,label = f"Optimal:{optimal_pipe['NPS']}")
        label_text = (f"Optimal :  {optimal_pipe['NPS']} \n"f" TAC: Rs.{optimal_pipe_total_annualized_cost:.2f} L/yr\n"f"v {optimal_pipe['Velocity_m_s']:.2f} m/s")
        plt.annotate(label_text,xy=(optimal_diameter,optimal_pipe_total_annualized_cost),xytext=(optimal_diameter+15,optimal_pipe_total_annualized_cost*1.6),arrowprops=dict(arrowstyle="->",color="black"),fontsize=9,fontweight="bold")
        plt.ylim(0,optimal_pipe_total_annualized_cost*3.0)
    else:
        plt.ylim(0,plot_total_annualised_cost_lakhs.min()*3.0)
    plt.xlabel("Pipe Inner Diameter (mm)")
    plt.ylabel("Annualized Cost (INR Lakhs / year)")
    plt.title("Pipe Diameter Techno-Economic Trade-Off(CAPEX Vs OPEX Vs TAC)")
    plt.grid(True,linestyle=":",alpha=0.6)
    plt.legend()
    plt.savefig(filename,dpi=100,bbox_inches="tight")
    plt.show()
    return
if __name__ == "__main__":
    catalog = load_pipe_catalog("pipe_catalog.csv")
    total_fitting_resistance = calculate_k_total(elbows_90 = 4,globe_valves=1)
    table,Result = optimize_pipe_size(catalog_dataframe=catalog,discharge=0.015,pipe_length=100,fluid_density=998,dynamic_viscosity=0.001,pump_efficiency=0.75,annual_operating_hours=8000,electricity_tariff=8.0,installation_factor=1.5,interest_rate=0.10,plant_lifetime=15,total_fitting_resistance=total_fitting_resistance,elevation_change=10.0,v_min=0.5,v_max=3.0,max_dp_per_100m_bar=0.5,only_common_epc=True)
    print(table.to_string(index=False))
    print("\nOptimal Pipe Selection:")
    if Result is None:
        print("No pipe satisfied all EPC constraints.")
    else:
        for key in Result:
            print(key, ":", Result[key])
    plot_total_annualised_cost_tradeoff(table, Result)