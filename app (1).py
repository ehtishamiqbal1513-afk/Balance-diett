import os
import streamlit as st
from groq import Groq

# Page configuration
st.set_page_config(
    page_title="Rs. 1,000/Day Pakistani Diet Planner",
    page_icon="🥗",
    layout="wide"
)

st.title("🥗 Rs. 1,000/Day Pakistani Balanced Diet Planner")
st.markdown(
    "Designed for **Jazab**, **Atizaz**, and **Ehtisham** — build balanced, budget-friendly Pakistani meal options within **Rs. 1,000 per day** per person, with AI meal customization powered by **Groq**."
)

COLLEAGUES = ["Jazab", "Atizaz", "Ehtisham"]

# Preset balanced Pakistani daily meal options (~Rs. 1,000/day per person)
PRESET_OPTIONS = {
    "Option 1: Classic Desi High-Protein & Fiber": {
        "total_cost": 960,
        "calories": "~2,150 kcal",
        "protein": "~88g",
        "meals": [
            ("Breakfast (Nashta)", "2 whole-wheat chapatis + 2 boiled eggs + 1 cup doodh patti (less sugar)", 230),
            ("Lunch", "1.5 cups chicken yakhni pulao / brown rice + 1 bowl daal chana + cucumber/onion salad", 380),
            ("Evening Snack", "1 cup tea + roasted chana (50g) or 1 seasonal fruit (guava/banana/apple)", 110),
            ("Dinner", "2 whole-wheat chapatis + 1 bowl mixed sabzi / tinda-gosht or grilled chicken piece + plain yogurt (dahi)", 240),
        ],
        "notes": "Balanced carbs, eggs/daal/chicken for protein, and yogurt/vegetables for digestion on a working shift."
    },
    "Option 2: Budget Lentil, Egg & Dairy Power": {
        "total_cost": 910,
        "calories": "~2,080 kcal",
        "protein": "~82g",
        "meals": [
            ("Breakfast (Nashta)", "2 rotis + omelette (2 eggs with tomato, onion, green chili) + 1 glass lassi or tea", 240),
            ("Lunch", "2 whole-wheat rotis + 1 bowl moong/masoor daal + 1 bowl bhindi/palak + salad", 290),
            ("Evening Snack", "1 cup chaat/boil lobia (chickpeas/kidney beans) with lemon & chaat masala + tea", 130),
            ("Dinner", "2 rotis + 1 small serving chicken karahi/shorba or keema + half cup dahi", 250),
        ],
        "notes": "Cost-effective everyday staples that keep energy steady without heavy oil or late-night heaviness."
    },
    "Option 3: Light & Lean Working-Shift Plan": {
        "total_cost": 980,
        "calories": "~1,980 kcal",
        "protein": "~92g",
        "meals": [
            ("Breakfast (Nashta)", "2 brown/whole-wheat rotis or oats/dalia with milk + 1 boiled egg", 220),
            ("Lunch", "1.5 cups steamed rice + 1 bowl daal mash/chana + grilled/tawa chicken breast (120g) + kachumber salad", 410),
            ("Evening Snack", "Green tea / kahwa + 1 banana or apple + handful of peanuts/chana", 120),
            ("Dinner", "1.5 rotis + 1 bowl lauki/tori/mix vegetable + 1 cup plain dahi", 230),
        ],
        "notes": "Slightly lighter portion control with extra lean protein and hydration to prevent afternoon sluggishness."
    }
}

# Initialize session state per colleague
if "colleague_state" not in st.session_state:
    st.session_state.colleague_state = {
        name: {
            "selected_option": list(PRESET_OPTIONS.keys())[idx % len(PRESET_OPTIONS)],
            "goal": "Balanced Maintenance & Energy",
            "diet_pref": "Standard Desi (No restrictions)",
            "ai_plan": None,
        }
        for idx, name in enumerate(COLLEAGUES)
    }

# Sidebar: Groq API & Budget Settings
with st.sidebar:
    st.header("⚙️ Groq AI Settings")
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        value=os.environ.get("GROQ_API_KEY", ""),
        help="Get a free API key from console.groq.com"
    )
    model_choice = st.selectbox(
        "Groq Model",
        options=[
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
        ],
        index=0
    )
    st.divider()
    daily_budget = st.slider("Daily Budget Cap per Person (Rs.)", min_value=700, max_value=1500, value=1000, step=50)
    st.caption("Default target is Rs. 1,000/day per colleague using typical Pakistani street/dhaba/home-cooked rates.")

# Top Overview Table for All Three Colleagues
st.subheader("👥 Team Daily Diet Overview (Rs. 1,000 Target)")
overview_rows = []
for name in COLLEAGUES:
    st_data = st.session_state.colleague_state[name]
    opt = PRESET_OPTIONS[st_data["selected_option"]]
    status = "Within Budget ✅" if opt["total_cost"] <= daily_budget else "Over Budget ⚠️"
    overview_rows.append({
        "Colleague": name,
        "Selected Option": st_data["selected_option"],
        "Est. Cost": f"Rs. {opt['total_cost']}",
        "Calories": opt["calories"],
        "Protein": opt["protein"],
        "Goal": st_data["goal"],
        "Status": status,
    })
st.dataframe(overview_rows, use_container_width=True, hide_index=True)

st.divider()

# Tabs for Jazab, Atizaz, and Ehtisham
tabs = st.tabs([f"👤 {name}" for name in COLLEAGUES])

for tab, name in zip(tabs, COLLEAGUES):
    with tab:
        state = st.session_state.colleague_state[name]

        col_left, col_right = st.columns([1.2, 1])

        with col_left:
            st.markdown(f"### {name}'s Daily Diet Option")
            chosen_opt = st.selectbox(
                "Choose a balanced Pakistani meal option:",
                options=list(PRESET_OPTIONS.keys()),
                index=list(PRESET_OPTIONS.keys()).index(state["selected_option"]),
                key=f"opt_{name}"
            )
            state["selected_option"] = chosen_opt
            option_data = PRESET_OPTIONS[chosen_opt]

            m1, m2, m3 = st.columns(3)
            m1.metric("Estimated Cost", f"Rs. {option_data['total_cost']}", delta=f"Rs. {daily_budget - option_data['total_cost']} left")
            m2.metric("Est. Calories", option_data["calories"])
            m3.metric("Est. Protein", option_data["protein"])

            st.markdown("#### Meal Breakdown")
            for meal_time, desc, cost in option_data["meals"]:
                st.markdown(f"- **{meal_time} (~Rs. {cost}):** {desc}")

            st.info(f"💡 **Note:** {option_data['notes']}")

        with col_right:
            st.markdown(f"### 🤖 Custom AI Plan for {name}")
            goal = st.selectbox(
                "Primary Health / Work Goal",
                [
                    "Balanced Maintenance & Energy",
                    "Weight Loss / Fat Control",
                    "Muscle & Strength Support",
                    "Light Digestion / Low Oil"
                ],
                index=[
                    "Balanced Maintenance & Energy",
                    "Weight Loss / Fat Control",
                    "Muscle & Strength Support",
                    "Light Digestion / Low Oil"
                ].index(state["goal"]),
                key=f"goal_{name}"
            )
            diet_pref = st.text_input(
                "Preferences / Notes (optional)",
                value=state["diet_pref"],
                placeholder="e.g., Less spicy, no tea after 6 PM, office lunch",
                key=f"pref_{name}"
            )
            state["goal"] = goal
            state["diet_pref"] = diet_pref

            if st.button(f"Generate Custom Plan for {name}", type="primary", key=f"btn_{name}"):
                if not api_key:
                    st.warning("Please enter your Groq API Key in the sidebar to generate a custom AI diet plan.")
                else:
                    with st.spinner(f"Creating a Rs. {daily_budget}/day Pakistani diet plan for {name}..."):
                        try:
                            client = Groq(api_key=api_key)
                            prompt = (
                                f"Create a balanced 1-day Pakistani diet plan for a working colleague named {name} "
                                f"with a strict daily budget of Rs. {daily_budget} PKR.
"
                                f"Goal: {goal}
"
                                f"Preferences/Notes: {diet_pref}
"
                                "Include Breakfast, Lunch, Evening Snack, and Dinner with realistic Pakistani foods "
                                "(roti/chapatis, daal, sabzi, eggs, chicken/fish/yogurt/chana/fruit), approximate item cost in PKR, "
                                "total daily cost under budget, estimated calories & protein, and practical tips for working hours.
"
                                "Keep it clear, structured, and easy to follow."
                            )
                            response = client.chat.completions.create(
                                model=model_choice,
                                messages=[
                                    {
                                        "role": "system",
                                        "content": "You are a practical nutrition planner specializing in affordable, balanced Pakistani everyday diets."
                                    },
                                    {"role": "user", "content": prompt}
                                ],
                                temperature=0.5,
                                max_tokens=700,
                            )
                            state["ai_plan"] = response.choices[0].message.content
                        except Exception as e:
                            st.error(f"Groq API error: {e}")

        if state["ai_plan"]:
            st.divider()
            st.markdown(f"### 📋 Personalized Groq Diet Plan — {name}")
            st.markdown(state["ai_plan"])
