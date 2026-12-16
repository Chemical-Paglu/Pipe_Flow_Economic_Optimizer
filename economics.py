#OPEX
from hydraulics import analyze_hydraulics
def opex(P_shaft,operating_hours,electricity_tariff):
    if operating_hours <0:
        raise ValueError("Please Put the Correct Value of Operating_Hours It cannot be negative")
    elif operating_hours >8760:
        raise ValueError("Please Put the Correct Value of Operating_Hours It cannot be greater than 8760")
    elif electricity_tariff <0:
        raise ValueError("Please Put the Correct Value of Electricity_Tarrif It cannot be negative")
    elif P_shaft <0:
        raise ValueError("Please Put the Correct Value of P_Shaft It cannot be negative")
    else:
        operational_cost = (P_shaft*operating_hours*electricity_tariff)/1000
    return operational_cost
#CAPEX
def capex(cost_factor,diameter,cost_exponent,length,installation_factor,interest,plant_lifetime):
    if cost_factor <=0:
        raise ValueError("Please Put the Correct Value of Cost_Factor It cannot be negative or 0")
    elif diameter <=0:
        raise ValueError("Please Put the Correct Value of Diameter It cannot be negative and zero")
    elif cost_exponent <=0:
        raise ValueError("Please Put the Correct Value of Cost_Exponent It cannot be negative or zero")
    elif length <=0:
        raise ValueError("Please Put the Correct Value of Length It cannot be negative or zero")
    elif installation_factor <0:
        raise ValueError("Please Put the Correct Value of Installation_Factor It cannot be negative")
    elif interest <0:
        raise ValueError("Please Put the Correct Value of Interest It cannot be negative")
    elif plant_lifetime <=0:
        raise ValueError("Please Put the Correct Value of Plant_Lifetime It cannot be negative or zero")
    C_installed = (1+installation_factor)*(cost_factor*length*(diameter**cost_exponent))
    if interest == 0:
        crf =  1/plant_lifetime
    else: 
        crf =  (interest*((1+interest)**plant_lifetime))/(((1+interest)**plant_lifetime)-1)
    annualized_CAPEX = C_installed*crf
    return annualized_CAPEX
def capex_from_unitcost(cost_per_m,length,installation_factor,interest,plant_lifetime):
    if cost_per_m <=0:
        raise ValueError("Please Put the Correct Value of cost_per_m It cannot be negative and zero")
    elif length <=0:
        raise ValueError("Please Put the Correct Value of length It cannot be negative or zero")
    elif installation_factor <0:
        raise ValueError("Please Put the Correct Value of installation_factor It cannot be negative")
    elif interest <0:
        raise ValueError("Please Put the Correct Value of interest It cannot be negative")
    elif plant_lifetime <=0:
        raise ValueError("Please Put the Correct Value of plant_lifetime It cannot be negative or Zero")
    c_installed = (cost_per_m*length)*(1+installation_factor)
    if interest == 0:
        crf =  1/plant_lifetime
    else:
        crf =  (interest*((1+interest)**plant_lifetime))/(((1+interest)**plant_lifetime)-1)
    unit_cost_capex = c_installed*crf
    return unit_cost_capex
def total_annualized_cost(discharge,length,diameter,absolute_roughness,density,viscosity,efficiency,operating_hours,electricity_tariff,cost_factor,cost_exponent,installation_factor,interest,plant_lifetime,k_fittings=0.0,elevation_change=0.0):
    result_1 = analyze_hydraulics(discharge,length,diameter,absolute_roughness,density,viscosity,efficiency,k_fittings,elevation_change)
    P_shaft = result_1["Pumping Power"]
    A_OPEX = opex(P_shaft,operating_hours,electricity_tariff)
    A_CAPEX = capex(cost_factor,diameter,cost_exponent,length,installation_factor,interest,plant_lifetime)
    TAC = A_OPEX + A_CAPEX
    result_2 = {"Annual OPEX":A_OPEX,"Annual CAPEX":A_CAPEX,"Total Annualized Costs":TAC}
    combined_Result = result_1 | result_2
    return combined_Result
def evaluate_catalog_pipe(discharge, length, diameter, absolute_roughness, density, viscosity, efficiency,
    operating_hours, electricity_tariff, cost_per_m, installation_factor, interest, plant_lifetime,
    k_fittings=0, elevation_change=0):
    result_1 = analyze_hydraulics(discharge,length,diameter,absolute_roughness,density,viscosity,efficiency,k_fittings, elevation_change)
    annulaized_opex = opex(result_1["Pumping Power"],operating_hours,electricity_tariff)
    annulaized_capex = capex_from_unitcost(cost_per_m,length,installation_factor,interest,plant_lifetime)
    tac = annulaized_capex + annulaized_opex
    result_2 = {"Annual OPEX":annulaized_opex,"Annual CAPEX":annulaized_capex,"Total Annualized Costs":tac}
    return result_1|result_2

if __name__ == "__main__":
    test_4in = evaluate_catalog_pipe(
        discharge=0.015, length=100, diameter=0.1023, absolute_roughness=0.000045,
        density=998, viscosity=0.001, efficiency=0.75,
        operating_hours=8000, electricity_tariff=8.0,
        cost_per_m=1205, installation_factor=1.5, interest=0.10, plant_lifetime=15,
        k_fittings=9.0, elevation_change=10.0
    )
    print("4-in Annual OPEX (INR):", round(test_4in["Annual OPEX"], 2))
    print("4-in Annual CAPEX (INR):", round(test_4in["Annual CAPEX"], 2))
    print("4-in TAC (INR):", round(test_4in["Total Annualized Costs"], 2))