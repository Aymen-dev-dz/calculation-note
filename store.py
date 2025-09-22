import streamlit as st

# -------------------------
# App : Vérification coffrage, plywood 18mm et poutres H20 (secondary & main)
# Language : Français
# -------------------------

st.set_page_config(page_title="Vérification Coffrage & H20", page_icon="🧱", layout="wide")
st.title("✅ Vérification Coffrage, Plywood 18mm et Poutres H20")
st.markdown("Calculs : charges, moment, cisaillement et flèche — affichage pas-à-pas et verdicts.")

# -------------------------
# SECTION 1 : Données générales (dalle + plywood)
# -------------------------
st.header("1) Données générales - dalle & plywood 18 mm")

col1, col2 = st.columns(2)
with col1:
    slab_thickness_cm = st.number_input("Épaisseur dalle (cm)", value=34.0, step=0.1)
    unit_weight_conc = st.number_input("Poids volumique béton (t/m³)", value=2.50, step=0.01)
    formwork_weight = st.number_input("Poids propre coffrage (t/m²)", value=0.05, step=0.01)
    live_load = st.number_input("Charge d'exploitation (t/m²)", value=0.20, step=0.01)

with col2:
    spacing_secondary = st.number_input("Entraxe poutrelles secondaires (m)", value=0.40, step=0.01)
    # L pour plywood check (en cm comme tu fournis)
    L_plywood_cm = st.number_input("Portée pour plywood L (cm)", value=40.0, step=1.0)
    # plywood properties (pour 1m wide sheet)
    plywood_width_cm = st.number_input("Largeur considérée plywood (cm)", value=100.0, step=1.0)
    E_plywood = st.number_input("Module d'élasticité plywood E (t/cm²)", value=100.48, step=0.01)
    I_plywood = st.number_input("Moment d'inertie plywood I (cm⁴)", value=48.6, step=0.01)
    Z_plywood = st.number_input("Module de résistance plywood Z (cm³)", value=54.0, step=0.01)
    f_allow_plywood = st.number_input("Contrainte admissible plywood (kg/cm²)", value=400.0, step=10.0)

st.markdown("---")

# --- charges
dead_load_tpm2 = slab_thickness_cm / 100.0 * unit_weight_conc  # t/m2
total_load_tpm2 = dead_load_tpm2 + live_load + formwork_weight  # t/m2

st.subheader("Charges (dalle)")
st.write(f"- Poids propre dalle = {dead_load_tpm2:.2f} t/m²")
st.write(f"- Charge totale (W = dead + live + formwork) = **{total_load_tpm2:.2f} t/m²**")

# -------------------------
# SECTION 2 : Vérification plywood (1m wide)
# -------------------------
st.header("2) Vérification plywood 18 mm (pour 1 m de largeur)")

st.markdown("**Données utilisées (plywood 18 mm, 1 m wide)**")
st.write(f"- Largeur considérée = {plywood_width_cm/100:.2f} m (={plywood_width_cm:.0f} cm)")
st.write(f"- Z disponible = {Z_plywood:.2f} cm³  •  I = {I_plywood:.2f} cm⁴  •  E = {E_plywood:.2f} t/cm²")
st.write(f"- Charge tributaire W = charge_surface × largeur = {total_load_tpm2:.2f} t/m² × 1.00 m = **{total_load_tpm2:.2f} t/m**")

# MOMENT plywood (L en m pour formule classique M = w L^2 / 8)
L_plywood_m = L_plywood_cm / 100.0
M_plywood = total_load_tpm2 * (L_plywood_m ** 2) / 8.0  # t.m
st.subheader("Check for moment (plywood)")
st.code(
    f"M = W × L² / 8\n"
    f"  = {total_load_tpm2:.2f} × ({L_plywood_m:.3f})² / 8\n"
    f"  = {M_plywood:.4f} t.m"
)

# Zreq from M and allowable stress (convert: M (t.m) -> kg.cm maybe simplified as in ton/cm2 approach)
# User used: Zreq = M*100 / (f_allow/1000 * 100) in previous code. We'll reproduce the clear algebra:
# We'll compute allowed bending using f_allow_plywood (kg/cm2). For clarity, follow the user's simplified formula:
Z_req = (M_plywood * 100.0) / ( (f_allow_plywood/1000.0) * 100.0 )  # cm3 (keeps same simplification used earlier)
st.write(f"Module requis Zreq (simplifié) = {Z_req:.2f} cm³")
if Z_plywood >= Z_req:
    st.success(f"✅ Z disponible ({Z_plywood:.2f} cm³) ≥ Zreq ({Z_req:.2f} cm³) → SAFE")
else:
    st.error(f"❌ Z disponible ({Z_plywood:.2f} cm³) < Zreq ({Z_req:.2f} cm³) → NON SAFE")

# DEFLECTION plywood
st.subheader("Check for deflection (plywood)")
# Using formula: D = 0.0068 * W * L^4 * 10 / (100 * E * I)  with L in cm, W in t/m (as used previously) -> result mm
W_plywood = total_load_tpm2  # t/m (tributary width 1m)
L4_ply = L_plywood_cm ** 4
numerator_ply = 0.0068 * W_plywood * L4_ply * 10.0
denominator_ply = 100.0 * E_plywood * I_plywood
D_ply_mm = numerator_ply / denominator_ply
limit_ply_mm = (L_plywood_cm / 300.0) * 10.0  # L/300 in mm (L in cm -> *10 to mm)

st.latex(r"D = \frac{0.0068 \cdot W \cdot L^4 \cdot 10}{100 \cdot E \cdot I}")
st.code(
    f"D = 0.0068 × {W_plywood:.2f} × ({int(L_plywood_cm)})^4 × 10 / (100 × {E_plywood:.2f} × {I_plywood:.2f})\n"
    f"  = {numerator_ply:.3f} / {denominator_ply:.3f}\n"
    f"  = {D_ply_mm:.2f} mm  <  (L/300 = {limit_ply_mm:.2f} mm)"
)
if D_ply_mm <= limit_ply_mm:
    st.success("....................... SAFE ✅")
else:
    st.error("....................... NON SAFE ❌")

st.markdown("---")

# -------------------------
# SECTION 3 : H20 beams (secondary each spacing_secondary, main spacing spacing_main)
# -------------------------
st.header("3) Vérification Poutres H20 (SECONDARY & MAIN)")

col3, col4 = st.columns(2)
with col3:
    spacing_secondary_input = st.number_input("Entraxe secondary H20 (m) — tributary width (ex: 0.40)", value=spacing_secondary, step=0.01)
    spacing_main_input = st.number_input("Entraxe main H20 (m) (ex: 1.20)", value=1.20, step=0.01)
with col4:
    E_h20 = st.number_input("Module d'élasticité E H20 (t/cm²)", value=85.0, step=0.1)
    I_h20 = st.number_input("Moment d'inertie I H20 (cm⁴)", value=4642.13, step=0.01)
    M_allow_h20 = st.number_input("Moment admissible H20 (t.m)", value=0.50, step=0.01)
    Q_allow_h20 = st.number_input("Effort tranchant admissible H20 (t)", value=1.10, step=0.01)
    deflection_ratio_h20 = st.selectbox("Limite flèche H20 L/n", [300, 360, 400, 500], index=3)

st.markdown("**Utilisation automatique : tributaire = spacing_secondary × charge_surface**")
W_h20_tpm = spacing_secondary_input * total_load_tpm2  # t/m

st.write(f"- spacing secondary = {spacing_secondary_input:.2f} m")
st.write(f"- spacing main = {spacing_main_input:.2f} m (souvent utilisé comme portée de vérif.)")
st.write(f"- Charge tributaire W = spacing_secondary × W_surface = {spacing_secondary_input:.2f} × {total_load_tpm2:.2f} = **{W_h20_tpm:.2f} t/m**")

# Use L for beam checks: use spacing_main_input as beam span L_beam (m)
L_beam_m = spacing_main_input

# CHECK MOMENT H20
st.subheader("CHECK FOR MOMENT (H20)")
M_h20 = W_h20_tpm * (L_beam_m ** 2) / 8.0  # t.m
st.code(
    f"M = W × L² / 8\n"
    f"  = {W_h20_tpm:.2f} × ({L_beam_m:.2f})² / 8\n"
    f"  = {M_h20:.4f} t.m  •  Allowable = {M_allow_h20:.2f} t.m"
)
if M_h20 <= M_allow_h20:
    st.success("................ SAFE ✅")
else:
    st.error("................ NON SAFE ❌")

# CHECK SHEAR H20
st.subheader("CHECK FOR SHEAR (H20)")
Q_h20 = 0.5 * W_h20_tpm * L_beam_m
st.code(
    f"Q = 0.5 × W × L\n"
    f"  = 0.5 × {W_h20_tpm:.2f} × {L_beam_m:.2f}\n"
    f"  = {Q_h20:.3f} t  •  Allowable = {Q_allow_h20:.2f} t"
)
if Q_h20 <= Q_allow_h20:
    st.success("................ SAFE ✅")
else:
    st.error("................ NON SAFE ❌")

# CHECK DEFLECTION H20
st.subheader("CHECK FOR DEFLECTION (H20)")
L_beam_cm = L_beam_m * 100.0  # cm
L4_h20 = L_beam_cm ** 4
numerator_h20 = 0.0068 * W_h20_tpm * L4_h20 * 10.0
denominator_h20 = 100.0 * E_h20 * I_h20
D_h20_mm = numerator_h20 / denominator_h20
limit_h20_mm = (L_beam_cm / deflection_ratio_h20) * 10.0  # mm

st.latex(r"D = \frac{0.0068 \cdot W \cdot L^4 \cdot 10}{100 \cdot E \cdot I}")
st.code(
    f"D = 0.0068 × {W_h20_tpm:.2f} × ({int(L_beam_cm)})^4 × 10 / (100 × {E_h20:.2f} × {I_h20:.2f})\n"
    f"  = {numerator_h20:.3f} / {denominator_h20:.3f}\n"
    f"  = {D_h20_mm:.3f} mm  <  (L/{deflection_ratio_h20} = {limit_h20_mm:.2f} mm)"
)
if D_h20_mm <= limit_h20_mm:
    st.success("................ SAFE ✅")
else:
    st.error("................ NON SAFE ❌")

st.markdown("---")

# -------------------------
# RÉSUMÉ final résumé (valeurs principales)
# -------------------------
st.header("Résumé rapide (valeurs clés)")
st.write(f"- Charge totale dalle = {total_load_tpm2:.2f} t/m²")
st.write(f"- Plywood (1m) : M = {M_plywood:.4f} t.m  •  D = {D_ply_mm:.2f} mm  •  L/300 = {limit_ply_mm:.2f} mm")
st.write(f"- H20 (secondary spacing {spacing_secondary_input:.2f} m, span used {L_beam_m:.2f} m) : W = {W_h20_tpm:.2f} t/m")
st.write(f"  •  M = {M_h20:.4f} t.m  •  Q = {Q_h20:.3f} t  •  D = {D_h20_mm:.3f} mm  •  Limit L/{deflection_ratio_h20} = {limit_h20_mm:.2f} mm")

st.caption("Remarque : Le calcul de Zreq et certaines conversions suivent ta méthode simplifiée initiale — j'ai gardé ces formules pour correspondre exactement à tes exemples. Si tu veux une conversion / vérification plus rigoureuse en kg·cm ou N·mm, je peux l'ajuster.")

st.markdown("---")




# -------------------------
# SECTION 5 : Cup-Lock Frame (séparé)
# -------------------------
st.header("5) Vérification Cup-Lock Frame (séparé)")

# Données Cup-Lock
cuplock_spacing = st.number_input("Entraxe main H20 considéré pour Cup-Lock (m)", value=1.20, step=0.01)
cuplock_length = st.number_input("Portée main H20 considérée pour Cup-Lock (m)", value=1.50, step=0.01)
W_cuplock = st.number_input("Charge tributaire W (t/m)", value=1.10*1.20, step=0.01)
allowable_cuplock = st.number_input("Charge admissible Cup-Lock Frame (t)", value=3.40, step=0.01)

# Calcul charge verticale
load_vertical_cuplock = W_cuplock * cuplock_length
st.write(f"Charge verticale = W × L = {W_cuplock:.2f} × {cuplock_length:.2f} = {load_vertical_cuplock:.2f} t")

# Vérification
if load_vertical_cuplock <= allowable_cuplock:
    st.success("✅ SAFE : Charge verticale ≤ admissible")
else:
    st.error("❌ NON SAFE : Charge verticale > admissible")

st.markdown("---")

# -------------------------
# SECTION : MAIN BEAM TIMBER H20
# -------------------------
st.header("MAIN BEAM TIMBER H20")

# Données MAIN BEAM avec clés uniques
spacing_main = st.number_input("Entraxe max entre main timbers H20 (m)", value=1.20, step=0.01, key="spacing_main")
length_main = st.number_input("Longueur max main timber H20 (m)", value=1.50, step=0.01, key="length_main")
W_main = st.number_input("Charge tributaire W (t/m)", value=1.32, step=0.01, key="W_main")  # 1.10*1.20
M_allow = st.number_input("Moment admissible H20 (t.m)", value=0.50, step=0.01, key="M_allow")
Q_allow = st.number_input("Effort tranchant admissible H20 (t)", value=1.10, step=0.01, key="Q_allow")
E_main = st.number_input("Module d'élasticité E H20 (t/cm²)", value=85.0, step=0.1, key="E_main")
I_main = st.number_input("Moment d'inertie I H20 (cm⁴)", value=4642.13, step=0.01, key="I_main")
deflection_limit = st.number_input("Limite flèche L/500 (mm)", value=1.00, step=0.01, key="deflection_limit")

# CHECK MOMENT
st.subheader("CHECK FOR MOMENT")
M_main = W_main * (length_main ** 2) / 8
st.write(f"M = W × L² / 8 = {W_main:.2f} × {length_main:.2f}² / 8 = {M_main:.4f} t.m")
if M_main <= M_allow:
    st.success("✅ SAFE")
else:
    st.error("❌ NON SAFE")

# CHECK SHEAR
st.subheader("CHECK FOR SHEAR")
Q_main = 0.5 * W_main * length_main
st.write(f"Q = 0.5 × W × L = 0.5 × {W_main:.2f} × {length_main:.2f} = {Q_main:.2f} t")
if Q_main <= Q_allow:
    st.success("✅ SAFE")
else:
    st.error("❌ NON SAFE")

# CHECK DEFLECTION
st.subheader("CHECK FOR DEFLECTION")
L_main_cm = length_main * 100
D_main_mm = 0.0068 * W_main * (L_main_cm ** 4) * 10 / (100 * E_main * I_main)
st.write(f"D = 0.0068 × W × L⁴ × 10 / (100 × E × I) = {D_main_mm:.2f} mm  <  limite = {deflection_limit:.2f} mm")
if D_main_mm <= deflection_limit:
    st.success("✅ SAFE")
else:
    st.error("❌ NON SAFE")
