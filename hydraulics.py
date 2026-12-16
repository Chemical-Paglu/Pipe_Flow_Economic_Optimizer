import math
from friction_solver import cal_Re, calculation_of_f
def cal_velocity(Discharge,Diameter):
    if Discharge < 0 or Diameter <= 0 :
        raise ValueError("Enter Correct Value Of Discharge or diameter it shouldn't be negative or zero")
    v = (4*Discharge)/(math.pi*((Diameter)**2))
    return v
def cal_P_drop(friction_factor,length,diameter,density,velocity):
    if friction_factor <0 or length <= 0 or diameter <= 0 or density <= 0 or velocity <0 :
        raise ValueError("Enter Correct Values friction_factor, length, diameter,Velocity and density can never be zero or negative ")
    else:
        del_P = (friction_factor*length*density*(velocity**2))/(diameter*2)
        return del_P
def pumping_power(Pressure_Drop, Discharge, efficiency):
    if Pressure_Drop <0 or Discharge <0 or efficiency >1 or efficiency <=0 :
        raise ValueError("Check the entered value of Pressure Drop , Discharge and Efficiency because none of them can be negative and also efficiency should be less than 1")
    else :
        P_shaft = (Pressure_Drop*Discharge)/(efficiency)
    return P_shaft
def analyze_hydraulics(Discharge,length,diameter,absolute_roughness,density,viscosity,efficiency,k_fittings=0.0, elevation_change=0.0):
    if k_fittings <0:
        raise ValueError("The Value of the K_Fittings Cannot be negative")
    v = cal_velocity(Discharge,diameter)
    rel_roughness = absolute_roughness/diameter
    Re = cal_Re(density,v,diameter,viscosity)
    f,_,_ = calculation_of_f(Re,rel_roughness)
    major_loss = cal_P_drop(f,length,diameter,density,v)
    minor_loss = k_fittings*((density*(v**2))/2)
    if Discharge == 0 :
        elevation_change_loss = 0.0
    else:
        elevation_change_loss = density*9.80665*elevation_change
    Pressure_Drop = major_loss + minor_loss + elevation_change_loss
    dp_per_100m_bar = ((major_loss+minor_loss)/length)*(100/1e5)
    P_Shaft = pumping_power(max(0.0,Pressure_Drop),Discharge,efficiency)
    result = {"Velocity": v,"Pressure Drop": Pressure_Drop,"Major Loss": major_loss,"Minor Loss": minor_loss,"Static Head": elevation_change_loss,"dP_per_100m_bar": dp_per_100m_bar,"Pumping Power": P_Shaft,"Friction Factor": f,"Reynolds Number": Re,}
    return result
# Crane TP-410 approximate K-values
def calculate_k_total(elbows_90=0, tees_branch=0, gate_valves=0, globe_valves=0, check_valves=0, entrance=0, exit_loss=0):
    if elbows_90 <0:
        raise ValueError("Please Enter Correct value of elbows_90 it must be positive")
    elif tees_branch <0:
        raise ValueError("Please Enter Correct value of tees_branch it must be positive")
    elif gate_valves <0:
        raise ValueError("Please Enter Correct value of gate_valves it must be positive")
    elif globe_valves <0:
        raise ValueError("Please Enter Correct value of globe_valves it must be positive")
    elif check_valves <0:
        raise ValueError("Please Enter Correct value of check_valves it must be positive")
    elif entrance <0:
        raise ValueError("Please Enter Correct value of entrance it must be positive")
    elif exit_loss <0:
        raise ValueError("Please Enter Correct value of Exit_loss it must be positive")
    k_total = 0.75 * elbows_90 + 1.20 * tees_branch + 0.20 * gate_valves + 6.00 * globe_valves + 2.00 * check_valves + 0.50 * entrance + 1.00 * exit_loss
    return k_total
if __name__ == "__main__":
    k_val = calculate_k_total(elbows_90=4, globe_valves=1)
    print("K_total (expected 9.0):", k_val)

    uphill = analyze_hydraulics(0.015, 100, 0.1023, 0.000045, 998, 0.001, 0.75, k_fittings=k_val, elevation_change=10.0)
    print("Uphill + Fittings:", uphill["Pressure Drop"], "| dP/100m (bar):", uphill["dP_per_100m_bar"])

    downhill = analyze_hydraulics(0.015, 100, 0.1023, 0.000045, 998, 0.001, 0.75, elevation_change=-50.0)
    print("Steep Downhill Power (expected 0.0):", downhill["Pumping Power"])

    idle = analyze_hydraulics(0.0, 100, 0.1023, 0.000045, 998, 0.001, 0.75, elevation_change=10.0)
    print("Zero Flow dP (expected 0.0):", idle["Pressure Drop"])