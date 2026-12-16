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
        CRF =  1/plant_lifetime
    else: 
        CRF =  (interest*((1+interest)**plant_lifetime))/(((1+interest)**plant_lifetime)-1)
    annualized_CAPEX = C_installed*CRF
    return annualized_CAPEX
def total_annualized_cost(discharge,length,diameter,absolute_roughness,density,viscosity,efficiency,operating_hours,electricity_tariff,cost_factor,cost_exponent,installation_factor,interest,plant_lifetime):
    result_1 = analyze_hydraulics(discharge,length,diameter,absolute_roughness,density,viscosity,efficiency)
    P_shaft = result_1["Pumping Power"]
    A_OPEX = opex(P_shaft,operating_hours,electricity_tariff)
    A_CAPEX = capex(cost_factor,diameter,cost_exponent,length,installation_factor,interest,plant_lifetime)
    TAC = A_OPEX + A_CAPEX
    result_2 = {"Annual OPEX":A_OPEX,"Annual CAPEX":A_CAPEX,"Total Annualized Costs":TAC}
    combined_Result = result_1 | result_2
    return combined_Result

