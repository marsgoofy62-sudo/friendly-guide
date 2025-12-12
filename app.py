import random
from typing import List, Tuple
import streamlit as st

# ---------- core logic ----------

def analyze_last_10(results: List[str]) -> Tuple[int, int]:
    if len(results) != 10:
        raise ValueError("You must provide exactly 10 results.")
    big_count = sum(1 for r in results if r.upper() == 'B')
    small_count = sum(1 for r in results if r.upper() == 'S')
    if big_count + small_count != 10:
        raise ValueError("Results must only contain 'B' or 'S'.")
    return big_count, small_count

def compute_prob_big(big_count: int, small_count: int) -> float:
    if big_count == small_count:
        return 0.5
    diff = abs(big_count - small_count)
    bias = min(0.2, 0.05 * diff)
    if small_count > big_count:
        p_big = 0.5 + bias
    else:
        p_big = 0.5 - bias
    return p_big

def predict_next(results: List[str], seed: int | None = None) -> dict:
    if seed is not None:
        random.seed(seed)
    big_count, small_count = analyze_last_10(results)
    p_big = compute_prob_big(big_count, small_count)
    draw = random.random()
    next_is_big = draw < p_big
    size_pred = "Big" if next_is_big else "Small"
    if next_is_big:
        number_pred = random.randint(5, 9)
    else:
        number_pred = random.randint(0, 4)
    color_pred = random.choice(["Red", "Green"])
    return {
        "big_count_last_10": big_count,
        "small_count_last_10": small_count,
        "prob_big": round(p_big, 3),
        "random_draw": round(draw, 3),
        "predicted_size": size_pred,
        "predicted_number": number_pred,
        "predicted_color": color_pred,
    }

# ---------- Streamlit UI ----------

st.title("Big / Small Predictor")

st.write(
    "Enter your last 10 results as **B** (Big) or **S** (Small), "
    "separated by spaces. Example: `S S B S B S S B S S`"
)

default_input = "S S B S B S S B S S"
user_str = st.text_input("Last 10 results (B/S):", value=default_input)

seed_val = st.number_input("Random seed (optional, for repeatable results):", value=123, step=1)

if st.button("Predict next outcome"):
    tokens = user_str.replace(",", " ").split()
    tokens = [t.upper() for t in tokens if t.strip()]

    if len(tokens) != 10 or any(t not in ("B", "S") for t in tokens):
        st.error("Please enter **exactly 10** values, each either 'B' or 'S'.")
    else:
        try:
            result = predict_next(tokens, seed=int(seed_val))
            st.subheader("Analysis & Prediction")
            st.write(f"Big count: {result['big_count_last_10']}")
            st.write(f"Small count: {result['small_count_last_10']}")
            st.write(f"Probability of Big: **{result['prob_big']}**")
            st.write("---")
            st.write(f"**Predicted size:** {result['predicted_size']}")
            st.write(f"**Predicted number (0–9):** {result['predicted_number']}")
            st.write(f"**Predicted color:** {result['predicted_color']}")
        except Exception as e:
            st.error(f"Error: {e}")
  
