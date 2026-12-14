import math
from friction_solver import cal_Re, calculation_of_f
import warnings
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
def analyze_hydraulics(Discharge,length,diameter,absolute_roughness,density,viscosity,efficiency):
    v = cal_velocity(Discharge,diameter)
    rel_roughness = absolute_roughness/diameter
    Re = cal_Re(density,v,diameter,viscosity)
    f,_,_ = calculation_of_f(Re,rel_roughness)
    Pressure_Drop = cal_P_drop(f,length,diameter,density,v)
    P_Shaft = pumping_power(Pressure_Drop,Discharge,efficiency)
    result = {"Velocity":v,"Pressure Drop":Pressure_Drop,"Pumping Power":P_Shaft,"Friction Factor":f,"Reynolds Number":Re}
    return result
