import marimo

__generated_with = "0.16.5"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import sympy as sp
    return (sp,)


@app.cell
def _():
    # Indata
    m = 150 # kg, lasten
    m_b = 20 # kg, balken
    g = 9.81 # m/s^2
    L = 2.0 # m, balkens längd
    return L, g, m, m_b


@app.cell
def _(L, sp):
    # Vektorer till punkter
    rr_AB = sp.Matrix([L, 0, 0])
    rr_AM = rr_AB/2
    return rr_AB, rr_AM


@app.cell
def _(sp):
    # Riktningar från enhetscirkeln
    v_B = sp.rad(180-45)
    v_D = sp.rad(180+60)
    ee_BC = sp.Matrix([sp.cos(v_B), sp.sin(v_B), 0])
    ee_CB = -ee_BC
    ee_CD = sp.Matrix([sp.cos(v_D), sp.sin(v_D), 0])
    return ee_BC, ee_CB, ee_CD


@app.cell
def _(ee_BC, ee_CB, ee_CD, g, m, m_b, sp):
    # Kraftvektorer
    S, T, R_Ax, R_Ay, R_Cx, R_Cy = sp.symbols("S, T, R_Ax, R_Ay, R_Cx, R_Cy", real=True)

    SS = sp.Matrix([0, S, 0])
    WW = m*g * sp.Matrix([0, -1, 0])

    RR_A = sp.Matrix([R_Ax, R_Ay, 0])
    TT_BC = T*ee_BC
    GG = m_b*g * sp.Matrix([0, -1, 0])

    TT_CB = T*ee_CB
    TT_CD = T*ee_CD
    RR_C = sp.Matrix([R_Cx, R_Cy, 0])
    return GG, RR_A, RR_C, R_Ax, R_Ay, R_Cx, R_Cy, S, SS, T, TT_BC, TT_CB, TT_CD, WW


@app.cell
def _(GG, RR_A, RR_C, SS, TT_BC, TT_CB, TT_CD, WW, rr_AB, rr_AM, sp):
    # Jämvikt
    eqn_F1 = sp.Eq(SS+WW, sp.Matrix([0,0,0]))

    eqn_F2 = sp.Eq(RR_A+TT_BC+(-SS)+GG, sp.Matrix([0,0,0]))
    eqn_M2 = sp.Eq(rr_AB.cross(TT_BC)+rr_AB.cross(-SS)+rr_AM.cross(GG), sp.Matrix([0,0,0]))

    eqn_F3 = sp.Eq(TT_CB+TT_CD+RR_C, sp.Matrix([0,0,0]))
    return eqn_F1, eqn_F2, eqn_F3, eqn_M2


@app.cell
def _(eqn_M2):
    eqn_M2
    return


@app.cell
def _(R_Ax, R_Ay, R_Cx, R_Cy, S, T, eqn_F1, eqn_F2, eqn_F3, eqn_M2, sp):
    # Lös!
    equations = [eqn_F1, eqn_F2, eqn_M2, eqn_F3]
    variables = [S, T, R_Ax, R_Ay, R_Cx, R_Cy]

    sol = sp.solve(equations, variables)
    sol
    return (sol,)


@app.cell
def _(R_Ay, sol):
    sol[R_Ay]
    return


@app.cell
def _(g, m_b):
    m_b*g/2
    return


if __name__ == "__main__":
    app.run()
