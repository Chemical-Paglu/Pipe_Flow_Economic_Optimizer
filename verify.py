from friction_solver import calculation_of_f
from hydraulics import analyze_hydraulics,calculate_k_total
from economics import  evaluate_catalog_pipe,opex
from optimizer import load_pipe_catalog,optimize_pipe_size
def verification(check_name,is_passed,passed,total):
    total = total + 1
    if is_passed:
        passed = passed + 1
        print("[PASS]",check_name)
    else:
        print("[FAIL]",check_name)
    return passed,total
passed = 0
total = 0
f_cal1,_,_ = calculation_of_f(1000,0.0005)
f_expected1 = 64/1000
rel_error1 = abs(f_cal1-f_expected1)/f_expected1
passed,total = verification("Check:1 Laminar Flow(f=64/Re)",rel_error1<1e-6,passed,total)
print(f"\n{passed}/{total} verification checks passed.")
print()
f_cal2,_,_ = calculation_of_f(100000,0.001)
f_expected2 = 0.022174
rel_error2 = abs(f_cal2-f_expected2)/f_expected2
passed,total = verification("Check:2 Turbulent Flow(Colebrook-White-Equation)",rel_error2<1e-3,passed,total)
print(f"\n{passed}/{total} verification checks passed.")
print()
k_calculated = calculate_k_total(elbows_90=4,globe_valves=1)
hydraulics_flat=analyze_hydraulics(Discharge=0.015,length=100.0,diameter=0.1023,absolute_roughness=0.000045,density=998,viscosity=0.001,efficiency=0.75,k_fittings=9.0,elevation_change=0.0)
hydraulics_uphill=analyze_hydraulics(Discharge=0.015,length=100.0,diameter=0.1023,absolute_roughness=0.000045,density=998,viscosity=0.001,efficiency=0.75,k_fittings=9.0,elevation_change=10.0)
p_drop_flat= hydraulics_flat["Pressure Drop"]
dp_per100m_bar_flat = hydraulics_flat["dP_per_100m_bar"]
p_drop_uphill = hydraulics_uphill["Pressure Drop"]
dp_per100m_bar_uphill = hydraulics_uphill["dP_per_100m_bar"]
rel_error3= abs(k_calculated-9)/9.0
passed,total = verification("Check:3 K_total",rel_error3<1e-6,passed,total)
print(f"\n{passed}/{total} verification checks passed.")
print()
rel_error4 = abs((p_drop_uphill-p_drop_flat)-(998*9.80665*10))/(998*9.80665*10)
passed,total = verification("Check:4 Pressure_Drop",rel_error4<1e-4,passed,total)
print(f"\n{passed}/{total} verification checks passed.")
print()
rel_error5 = abs(dp_per100m_bar_uphill-dp_per100m_bar_flat)/(dp_per100m_bar_flat)
passed,total = verification("Check:5 dp_per_100m_bar",rel_error5<1e-6,passed,total)
print(f"\n{passed}/{total} verification checks passed.")
print()
hydraulics_downhill = analyze_hydraulics(Discharge=0.015,length=100.0,diameter=0.1023,absolute_roughness=0.000045,density=998,viscosity=0.001,efficiency=0.75,k_fittings=9.0,elevation_change=-50.0)
pumping_power = hydraulics_downhill["Pumping Power"]
passed,total = verification("Check:6 Pumping Power",pumping_power==0,passed,total)
print(f"\n{passed}/{total} verification checks passed.")
print()
zero_power_case_evaluation = evaluate_catalog_pipe(discharge=0.0,length=100.0,diameter=0.1023,absolute_roughness=0.000045,density=998,viscosity=0.001,efficiency=0.75,operating_hours=8000,electricity_tariff=8.0,cost_per_m=1205,installation_factor=1.5,interest=0.10,plant_lifetime=15,k_fittings=9.0,elevation_change=10.0)
zero_power_case_annual_CAPEX=zero_power_case_evaluation["Annual CAPEX"]
zero_power_case_annual_OPEX=zero_power_case_evaluation["Annual OPEX"]
zero_power_case_annual_TAC=zero_power_case_evaluation["Total Annualized Costs"]
passed,total = verification("Check:7 OPEX Verification",zero_power_case_annual_OPEX==0.0,passed,total)
print(f"\n{passed}/{total} verification checks passed.")
print()
rel_error6=abs(zero_power_case_annual_TAC-zero_power_case_annual_CAPEX)/zero_power_case_annual_TAC
passed,total = verification("Check:8 TAC and CAPEX Verification",rel_error6<1e-6,passed,total)
print(f"\n{passed}/{total} verification checks passed.")
print()
catalog = load_pipe_catalog("pipe_catalog.csv")
_, winner_epc = optimize_pipe_size(catalog_dataframe=catalog, discharge=0.015, pipe_length=100,fluid_density=998, dynamic_viscosity=0.001, pump_efficiency=0.75,annual_operating_hours=8000, electricity_tariff=8.0,installation_factor=1.5, interest_rate=0.10, plant_lifetime=15,total_fitting_resistance=k_calculated, elevation_change=10.0,only_common_epc=True)
_,winner_all = optimize_pipe_size(catalog_dataframe=catalog, discharge=0.015, pipe_length=100,fluid_density=998, dynamic_viscosity=0.001, pump_efficiency=0.75,annual_operating_hours=8000, electricity_tariff=8.0,installation_factor=1.5, interest_rate=0.10, plant_lifetime=15,total_fitting_resistance=k_calculated, elevation_change=10.0,only_common_epc=False)
epc_check_passed = (winner_epc is not None and winner_all is not None and winner_epc["NPS"] == "6 in"and winner_all["NPS"] == "5 in")
passed, total = verification("Check:9 EPC Standard Size Override (6 in vs 5 in)", epc_check_passed, passed, total)
print()
error_caught = False
try:
    opex(1000, 9000, 8.0) 
except ValueError:
    error_caught = True
passed, total = verification("Check:10 Input Guardrail (Invalid Operating Hours)", error_caught, passed, total)
print(f"\nSummary: {passed}/{total} verification checks passed.")