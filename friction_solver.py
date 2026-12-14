import math 
import warnings

def cal_Re(density,velocity,diameter,viscosity):
    if density <=0 or velocity <0 or diameter <=0 or viscosity <=0 :
        raise ValueError("Density , Velocity , Diameter and Viscosity cannot be negative or 0")
    Re = (density*velocity*diameter)/viscosity
    return Re
''' We have assumed 1/root f as an x so that we can create function and solve problems more easily '''
def C_W_equation(Re,Rel_Rough,X):
    if Rel_Rough< 0:
        raise ValueError("Relative Roughness Cannot be negative")
    function_of_f = X + (2*math.log10((Rel_Rough/3.7)+((2.51*X)/Re)))
    return function_of_f
''' We have assumed 1/root fo as an Xo so that we can create function and solve problems more easily '''
def initial_value_of_f(Re,Rel_Rough):
    if Rel_Rough < 0 :
        raise ValueError("Relative Roughness Cannot be negative")
    Xo = (-1)*(1.8*math.log10(((Rel_Rough/3.7)**1.11)+(6.9/Re)))
    return (1/((Xo)**2))
def der_CW_equation(Re,Rel_Rough,X):
    if Rel_Rough <0:
        raise ValueError("Relative Roughness Cannot be negative")
    derivative = 1 + ((5.02/math.log(10))/(((Re*(Rel_Rough))/3.7)+(2.51*X)))
    return derivative
def Solve_CW_Equation(Re,Rel_Rough):
    X0 = 1/((initial_value_of_f(Re,Rel_Rough))**0.5)
    for i in range(1,101):
        X1 = X0 - (C_W_equation(Re,Rel_Rough,X0)/(der_CW_equation(Re,Rel_Rough,X0)))
        if (X1 ==0 or X1 < 0):
            raise RuntimeError("Can't Calculate f cuz X1 is 0 or negative ")
        residual = C_W_equation(Re,Rel_Rough,X1)
        if math.isclose(residual, 0, abs_tol=1e-10):
            return 1/(X1**2),i,abs(residual)
        X0 = X1
    raise RuntimeError("Did not converge in 100 iterations")
def calculation_of_f(Re,Rel_Rough):
    if Rel_Rough <0:
        raise ValueError("Relative Roughness Cannot be negative")
    elif Re < 0 :
        raise ValueError("Check the values ReNo cannot be negative ")
    elif Re == 0 :
        return 0.0,0,0.0
    elif Re < 2100 and Re > 0:
        f = 64/Re
        return f,0,0.0
    elif Re > 4000:
        f = Solve_CW_Equation(Re,Rel_Rough)
        return f
    else :
        warnings.warn("Flow is Transitional So please BeAware")
        f = Solve_CW_Equation(Re,Rel_Rough)
        return f