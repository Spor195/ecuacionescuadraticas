import math
import cmath
import random
import time
from typing import List, Tuple, Dict, Any

import streamlit as st

# -----------------------------
# Utilidades generales
# -----------------------------

def is_perfect_square(n: int) -> bool:
    if n < 0:
        return False
    r = int(math.isqrt(n))
    return r * r == n

def sort_roots(r1: complex, r2: complex) -> Tuple[complex, complex]:
    """Ordena raíces por (parte real, parte imaginaria)."""
    key1 = (round(r1.real, 12), round(r1.imag, 12))
    key2 = (round(r2.real, 12), round(r2.imag, 12))
    return (r1, r2) if key1 <= key2 else (r2, r1)

def almost_equal(z1: complex, z2: complex, tol: float = 1e-6) -> bool:
    return abs(z1 - z2) <= tol

def pairs_almost_equal(p1: Tuple[complex, complex], p2: Tuple[complex, complex], tol: float = 1e-6) -> bool:
    a1, a2 = sort_roots(p1[0], p1[1])
    b1, b2 = sort_roots(p2[0], p2[1])
    return almost_equal(a1, b1, tol) and almost_equal(a2, b2, tol)

def fmt_complex(z: complex, ndigits: int = 3) -> str:
    """Formatea un número complejo a + bi con ndigits decimales; simplifica si imag ~ 0."""
    r = round(z.real, ndigits)
    i = round(z.imag, ndigits)
    if abs(i) < 10**(-ndigits):
        # Real puro
        return f"{r:g}"
    sign = "+" if i >= 0 else "−"
    i_abs = abs(i)
    if abs(i_abs - 1) < 10**(-ndigits):
        i_part = "i"
    else:
        i_part = f"{i_abs:g}i"
    return f"{r:g} {sign} {i_part}"

def fmt_root_pair(p: Tuple[complex, complex], ndigits: int = 3) -> str:
    x1, x2 = sort_roots(p[0], p[1])
    return f"({fmt_complex(x1, ndigits)}, {fmt_complex(x2, ndigits)})"

def quadratic_roots(a: int, b: int, c: int) -> Tuple[complex, complex]:
    D = b*b - 4*a*c
    sqrtD = cmath.sqrt(D)  # maneja D<0
    x1 = (-b + sqrtD) / (2*a)
    x2 = (-b - sqrtD) / (2*a)
    return sort_roots(x1, x2)

def discriminant(a: int, b: int, c: int) -> int:
    return b*b - 4*a*c

def factorization_str(a: int, roots: Tuple[complex, complex], ndigits: int = 3) -> str:
    """Devuelve una factorización simbólica: a(x - x1)(x - x2). Para reales, muestra valores redondeados."""
    x1, x2 = roots
    s1 = fmt_complex(x1, ndigits)
    s2 = fmt_complex(x2, ndigits)
    return f"{a:g}·(x − {s1})·(x − {s2})"

# -----------------------------
# Generación de ejercicios
# -----------------------------

def sample_int_excluding(low: int, high: int, exclude: List[int]) -> int:
    while True:
        v = random.randint(low, high)
        if v not in exclude:
            return v

def make_easy_integer_roots(settings: Dict[str, Any]) -> Tuple[int, int, int]:
    # Elegimos dos raíces enteras y un 'a' pequeño
    r1 = sample_int_excluding(-9, 9, [0])
    r2 = sample_int_excluding(-9, 9, [])
    a = random.choice([1, 1, 1, 2, 3])  # sesgo a=1
    # a(x - r1)(x - r2) -> ax^2 - a(r1+r2)x + a*r1*r2
    b = -a * (r1 + r2)
    c = a * r1 * r2
    return a, b, c

def make_real_noninteger_roots(settings: Dict[str, Any]) -> Tuple[int, int, int]:
    # Elegimos a,b,c al azar con D>0 y no cuadrado perfecto
    low, high = settings["coef_min"], settings["coef_max"]
    for _ in range(10_000):
        a = sample_int_excluding(1, 6, [0])
        b = random.randint(low, high)
        c = random.randint(low, high)
        D = discriminant(a, b, c)
        if D > 0 and not is_perfect_square(D):
            return a, b, c
    return 1, -3, -1  # D=13

def make_any_real_roots(settings: Dict[str, Any]) -> Tuple[int, int, int]:
    # Elegimos a,b,c con D>=0 (permitimos raíz doble rara vez)
    low, high = settings["coef_min"], settings["coef_max"]
    for _ in range(10_000):
        a = sample_int_excluding(1, 6, [0])
        b = random.randint(low, high)
        c = random.randint(low, high)
        D = discriminant(a, b, c)
        if D >= 0:
            return a, b, c
    return 1, -2, -3  # D=16

def make_complex_roots(settings: Dict[str, Any]) -> Tuple[int, int, int]:
    # Elegimos a,b,c con D<0
    low, high = settings["coef_min"], settings["coef_max"]
    for _ in range(10_000):
        a = sample_int_excluding(1, 6, [0])
        b = random.randint(low, high)
        c = random.randint(low, high)
        D = discriminant(a, b, c)
        if D < 0:
            return a, b, c
    return 1, 2, 5  # D<0

def generate_question(settings: Dict[str, Any]) -> Dict[str, Any]:
    difficulty = settings["difficulty"]
    mode = settings["mode"]
    if difficulty == "Fácil (raíces enteras)":
        a, b, c = make_easy_integer_roots(settings)
    elif difficulty == "Media (reales)":
        a, b, c = make_any_real_roots(settings)
    elif difficulty == "Difícil (irracionales reales)":
        a, b, c = make_real_noninteger_roots(settings)
    else:  # "Experto (complejas)"
        a, b, c = make_complex_roots(settings)

    # Si el usuario no permite complejas, forzamos D>=0
    if (not settings["allow_complex"]) and discriminant(a, b, c) < 0:
        a, b, c = make_any_real_roots(settings)

    x1, x2 = quadratic_roots(a, b, c)
    D = discriminant(a, b, c)

    options, correct_idx = None, None
    if mode == "Opción múltiple":
        options, correct_idx = generate_mcq_options(a, b, c, (x1, x2), settings)

    qid = int(time.time() * 1e6) + random.randint(0, 999)  # id único
    question = {
        "id": qid,
        "a": a,
        "b": b,
        "c": c,
        "D": D,
        "roots": (x1, x2),
        "mode": mode,
        "options": options,
        "correct_idx": correct_idx,
        "created_at": time.time(),
        "ndigits": settings["ndigits"],
    }
    return question

# -----------------------------
# Generación de distractores MCQ
# -----------------------------

def wrong_roots_variants(a: int, b: int, c: int) -> List[Tuple[complex, complex]]:
    D = b*b - 4*a*c
    variants = []

    # 1) Error de signo en b: (b ± √D) / (2a)
    try:
        sr = cmath.sqrt(D)
        v1 = ((b + sr) / (2*a), (b - sr) / (2*a))
        variants.append(sort_roots(*v1))
    except Exception:
        pass

    # 2) Error en el denominador: (-b ± √D) / (a)  (falta el 2)
    try:
        sr = cmath.sqrt(D)
        v2 = ((-b + sr) / (a), (-b - sr) / (a))
        variants.append(sort_roots(*v2))
    except Exception:
        pass

    # 3) Error dentro de la raíz: (-b ± √(b^2 + 4ac)) / (2a)
    try:
        sr = cmath.sqrt(b*b + 4*a*c)
        v3 = ((-b + sr) / (2*a), (-b - sr) / (2*a))
        variants.append(sort_roots(*v3))
    except Exception:
        pass

    # 4) Intercambiar c por b en la fórmula (erróneo)
    try:
        sr = cmath.sqrt(c*c - 4*a*b)
        v4 = ((-c + sr) / (2*a), (-c - sr) / (2*a))
        variants.append(sort_roots(*v4))
    except Exception:
        pass

    # 5) Usar D/2 en lugar de sqrt(D): (-b ± D/2) / (2a)
    try:
        halfD = D / 2.0
        v5 = ((-b + halfD) / (2*a), (-b - halfD) / (2*a))
        variants.append(sort_roots(*v5))
    except Exception:
        pass

    return variants

def generate_mcq_options(a: int, b: int, c: int, roots: Tuple[complex, complex], settings: Dict[str, Any]) -> Tuple[List[str], int]:
    """Genera una lista de opciones en texto y el índice correcto."""
    correct = sort_roots(roots[0], roots[1])
    distractors_raw = wrong_roots_variants(a, b, c)

    # Añadir variaciones simples: redondeos o permutar signos
    x1, x2 = correct
    small = 0.5 + random.random()  # entre 0.5 y 1.5
    distractors_raw.append(sort_roots(x1 + small, x2 - small))
    distractors_raw.append(sort_roots(x1 - small, x2 + small))

    # Filtrar duplicados respecto al correcto
    uniq: List[Tuple[complex, complex]] = []
    for cand in distractors_raw:
        if not pairs_almost_equal(cand, correct, tol=1e-6):
            if all(not pairs_almost_equal(cand, u, tol=1e-6) for u in uniq):
                uniq.append(cand)

    random.shuffle(uniq)
    distractors = uniq[:3]
    while len(distractors) < 3:
        jitter = random.uniform(0.8, 1.2)
        distractors.append(sort_roots(x1 * jitter, x2 / jitter))

    options_pairs = distractors + [correct]
    random.shuffle(options_pairs)
    options_text = [fmt_root_pair(p, settings["ndigits"]) for p in options_pairs]
    correct_idx = options_pairs.index(correct)
    return options_text, correct_idx

# -----------------------------
# UI y lógica principal
# -----------------------------

st.set_page_config(page_title="Práctica de Ecuaciones Cuadráticas", page_icon="🧮", layout="centered")

st.title("Práctica de ecuaciones cuadráticas")
st.caption("Generación aleatoria de ejercicios, opción múltiple o entrada libre, con solución paso a paso y puntaje.")

with st.sidebar:
    st.header("Configuración")
    mode = st.radio(
        "Modo de respuesta",
        ["Opción múltiple", "Entrada libre"],
        index=0,
        help="En 'Entrada libre' solo se permiten raíces reales."
    )
    difficulty = st.selectbox(
        "Dificultad",
        ["Fácil (raíces enteras)", "Media (reales)", "Difícil (irracionales reales)", "Experto (complejas)"],
        index=0
    )
    allow_complex = st.toggle("Permitir raíces complejas", value=(difficulty == "Experto (complejas)"))
    coef_min, coef_max = st.slider("Rango de coeficientes b y c", -20, 20, (-10, 10))
    ndigits = st.slider("Decimales para mostrar", 0, 6, 3)
    tol = 10 ** (-ndigits) if ndigits > 0 else 1e-6
    st.divider()
    if "stats" not in st.session_state:
        st.session_state.stats = {"attempts": 0, "correct": 0}
    colA, colB, colC = st.columns(3)
    colA.metric("Intentos", st.session_state.stats["attempts"])
    colB.metric("Aciertos", st.session_state.stats["correct"])
    acc = (st.session_state.stats["correct"] / st.session_state.stats["attempts"] * 100) if st.session_state.stats["attempts"] else 0.0
    colC.metric("Precisión", f"{acc:.1f}%")
    if st.button("Reiniciar puntaje"):
        st.session_state.stats = {"attempts": 0, "correct": 0}

settings = {
    "mode": mode,
    "difficulty": difficulty,
    "allow_complex": allow_complex,
    "coef_min": coef_min,
    "coef_max": coef_max,
    "ndigits": ndigits,
    "tol": tol,
}

def ensure_question():
    if "question" not in st.session_state:
        st.session_state.question = generate_question(settings)
    else:
        q = st.session_state.question
        if q.get("mode") != settings["mode"] or (settings["allow_complex"] is False and q["D"] < 0):
            st.session_state.question = generate_question(settings)

ensure_question()
q = st.session_state.question

# Enunciado
a, b, c = q["a"], q["b"], q["c"]
st.subheader("Ejercicio")
st.latex(rf"{a}x^2 + {b}x + {c} = 0")

# Modo de respuesta
answered = False
is_correct = False
feedback_area = st.empty()

if q["mode"] == "Opción múltiple":
    if q["options"] is None:
        q["options"], q["correct_idx"] = generate_mcq_options(a, b, c, q["roots"], settings)

    st.write("Seleccione el **par ordenado de raíces** (x₁, x₂).")
    sel_key = f"selected_idx_{q['id']}"
    prev_idx = st.session_state.get(sel_key, None)
    idx = st.radio(
        "Opciones",
        list(range(len(q["options"]))),
        format_func=lambda i: q["options"][i],
        index=prev_idx if prev_idx is not None else 0,
        key=sel_key,
    )

    cols = st.columns([1, 1, 1])
    check = cols[0].button("Verificar respuesta")
    new_ex = cols[1].button("Nuevo ejercicio")
    show_sol = cols[2].toggle("Mostrar solución", value=False)

    if check:
        st.session_state.stats["attempts"] += 1
        answered = True
        is_correct = (idx == q["correct_idx"])
        if is_correct:
            st.session_state.stats["correct"] += 1
        feedback_area.success("¡Correcto! 🎉" if is_correct else "Respuesta incorrecta.")

    if new_ex:
        st.session_state.question = generate_question(settings)
        st.experimental_rerun()

    if show_sol or answered:
        D = q["D"]
        x1, x2 = q["roots"]
        st.markdown("### Solución paso a paso")
        st.latex(r"D = b^2 - 4ac")
        st.latex(rf"D = {b}^2 - 4\cdot {a}\cdot {c} = {D}")
        if D > 0:
            st.info("El discriminante es positivo: dos raíces reales distintas.")
        elif D == 0:
            st.info("El discriminante es cero: raíz real doble.")
        else:
            st.info("El discriminante es negativo: raíces complejas conjugadas.")
        st.latex(r"x = \dfrac{-b \pm \sqrt{D}}{2a}")
        st.latex(rf"x_{{1,2}} = \dfrac{{{-b} \pm \sqrt{{{D}}}}}{{2\cdot {a}}}")
        st.write(f"Raíces: **{fmt_root_pair((x1, x2), q['ndigits'])}**")
        st.write("Factorización: ")
        st.latex(rf"{a} (x - ({fmt_complex(x1, q['ndigits'])})) (x - ({fmt_complex(x2, q['ndigits'])}))")

else:
    if q["D"] < 0:
        st.warning("Esta pregunta tiene raíces complejas. Genere un nuevo ejercicio o permita complejas en la barra lateral.")
    st.write("Ingrese las **dos raíces reales** con x₁ ≤ x₂ (redondeo automático).")
    x1_in = st.number_input("x₁", key=f"x1_{q['id']}")
    x2_in = st.number_input("x₂", key=f"x2_{q['id']}")

    cols = st.columns([1, 1, 1])
    check = cols[0].button("Verificar respuesta")
    new_ex = cols[1].button("Nuevo ejercicio")
    show_sol = cols[2].toggle("Mostrar solución", value=False)

    if check:
        st.session_state.stats["attempts"] += 1
        answered = True
        xr = quadratic_roots(a, b, c)
        x1_true, x2_true = xr
        user_pair = sort_roots(complex(x1_in, 0), complex(x2_in, 0))
        is_correct = pairs_almost_equal(user_pair, xr, tol=settings['tol'])
        if is_correct:
            st.session_state.stats["correct"] += 1
        feedback_area.success("¡Correcto! 🎉" if is_correct else "Respuesta incorrecta.")

    if new_ex:
        st.session_state.question = generate_question(settings)
        st.experimental_rerun()

    if show_sol or answered:
        D = q["D"]
        x1, x2 = q["roots"]
        st.markdown("### Solución paso a paso")
        st.latex(r"D = b^2 - 4ac")
        st.latex(rf"D = {b}^2 - 4\cdot {a}\cdot {c} = {D}")
        if D > 0:
            st.info("El discriminante es positivo: dos raíces reales distintas.")
        elif D == 0:
            st.info("El discriminante es cero: raíz real doble.")
        else:
            st.info("El discriminante es negativo: raíces complejas conjugadas.")
        st.latex(r"x = \dfrac{-b \pm \sqrt{D}}{2a}")
        st.latex(rf"x_{{1,2}} = \dfrac{{{-b} \pm \sqrt{{{D}}}}}{{2\cdot {a}}}")
        st.write(f"Raíces: **{fmt_root_pair((x1, x2), q['ndigits'])}**")
        st.write("Factorización: ")
        st.latex(rf"{a} (x - ({fmt_complex(x1, q['ndigits'])})) (x - ({fmt_complex(x2, q['ndigits'])}))")

st.divider()
with st.expander("Sugerencias de uso / notas"):
    st.markdown(
        """
        - La pregunta se **congela** hasta que pulse *Nuevo ejercicio*. Las opciones no cambian durante la verificación.
        - En *Opción múltiple*, seleccione el **par (x₁, x₂)**. Para complejas se muestran como `a ± bi`.
        - En *Entrada libre*, la verificación usa una tolerancia acorde a los decimales configurados.
        - Puede controlar la dificultad y el rango de coeficientes desde la barra lateral.
        """
    )
