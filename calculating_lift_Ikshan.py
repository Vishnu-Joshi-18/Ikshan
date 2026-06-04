import math 
import sympy as sp
import csv
import os

'''Wingspan = 0.75m 
Taking C_L_alpha = 0.12 as constant 

L = 0.5 * rho * v^2 * C_l * S
L = 0.5 * rho * v^2 * C_L_alpha * alpha_eff * Chord_length(x) * dx
'''

semi_wingspan = 0.75
kink_fraction = 0.45  #what % of wingspan is location is kink
# At kink = 0.45 --> (0,0.3375 )

root_x_position = 0
kink_x_position = kink_fraction*semi_wingspan
tip_x_position = semi_wingspan

root_chord_length = 0.55
wingtip_chord_length = 0.125
kink_chord_length = 0.125

root_alpha_zero = -0.75 #angle of attack for zero lift for that airfoil
kink_alpha_zero = 0
tip_alpha_zero = 0

washout_angle = -1
geometric_physical_angle_of_attack = 2.75
#currently calculating at Angle of Attack = 0

rho = 1.225
v= 20
C_l_alpha = 0.12

# #Chord length - c(x) as a function of x
# def chord_length(x):
#     if (x<= kink_x_position):
#         c = root_chord_length - ( (root_chord_length-kink_chord_length)/kink_x_position)

x = sp.Symbol('x')
alpha_eff = sp.Symbol('alpha_eff')

# Inner wing  (Root to Kink)
inner_c = root_chord_length - ((root_chord_length - kink_chord_length) / kink_x_position)*x

# Outer wing (Kink to Tip)
outer_c = kink_chord_length - ( (kink_chord_length - wingtip_chord_length)/(tip_x_position - kink_x_position) )*(x - kink_x_position)

# Create the piecewise expression for chord length
chord_length_x = sp.Piecewise(
    (inner_c, x <= kink_x_position),
    (outer_c, x <= tip_x_position),
    (0, True) # 0 chord length outside the physical wing limits
)

# Simplify the piecewise function 
c_x_simplified = sp.simplify(chord_length_x)
#sp.simplify basically makes it 

print("Chord length as a function of x : \n")
print(c_x_simplified)
print("\n")

#Now to calculate alpha_zero

alpha_zero_inner = root_alpha_zero - ((root_alpha_zero - kink_alpha_zero)/(kink_x_position-root_x_position))*x

alpha_zero_outer = kink_alpha_zero - ( (kink_alpha_zero - tip_alpha_zero )/(tip_x_position - kink_x_position) )*(x - kink_x_position)

#print(f'The alpha_zero front  {alpha_zero_inner}')

alpha_zero_x = sp.Piecewise(
    (alpha_zero_inner, x <= kink_x_position),
    (alpha_zero_outer, x <= tip_x_position),
    (0, True) 
)

# Simplify the piecewise function 
alpha_zero_x_simplified = sp.simplify(alpha_zero_x)

print("Alpha zero as a function of x : \n")
print(alpha_zero_x_simplified)
print("\n")

#The geometric angle of attack = physical/geometric angle of attack + washout 
alpha_geometric = geometric_physical_angle_of_attack + washout_angle*x/tip_x_position

alpha_eff = alpha_geometric - alpha_zero_x_simplified
print("Alpha effective as a function of x : \n")
print(alpha_eff)

dL = 2* (0.5 * rho * (v**2) * C_l_alpha * alpha_eff * c_x_simplified)

# Integrate dL with respect to x, from the root (0) to the tip
Total_Lift = sp.integrate(dL, (x, 0, tip_x_position))

print(f"Total lift generated is : \n {Total_Lift} N")

#Now saving it all to a CSV File
lift_generated = float(Total_Lift)

filename = "lift_data.csv"

row_data = {
    "semi_wingspan": semi_wingspan,
    "kink_fraction": kink_fraction,
    "root_x_position": root_x_position,
    "kink_x_position": kink_x_position,
    "tip_x_position": tip_x_position,
    "root_chord_length": root_chord_length,
    "wingtip_chord_length": wingtip_chord_length,
    "kink_chord_length": kink_chord_length,
    "root_alpha_zero": root_alpha_zero,
    "kink_alpha_zero": kink_alpha_zero,
    "tip_alpha_zero": tip_alpha_zero,
    "washout_angle": washout_angle,
    "geometric_physical_angle_of_attack": geometric_physical_angle_of_attack,
    "v": v,
    "C_l_alpha": C_l_alpha,
    "Lift_generated": lift_generated
}

file_exists = os.path.isfile(filename)

with open(filename, mode="a", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=row_data.keys())

    if not file_exists:
        writer.writeheader()

    writer.writerow(row_data)

print(f"Saved data to {filename}")
